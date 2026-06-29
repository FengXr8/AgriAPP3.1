"""
真实 ONNX 模型推理服务
- 公有方法签名与 MockRecognitionService 完全一致，便于替换
- 四道稳定性防线：大小上限 / 长边压缩 / 低置信拦截 / 并发控制
- 图像预处理与 train_model.py 严格逐行对齐
"""
import io
import json
import os
import threading
import time
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

import numpy as np
import onnxruntime as ort
from PIL import Image

from config import settings

_TRAIN_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
_TRAIN_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)
_EXPECTED_INPUT_SIZE = (224, 224)

MAX_IMAGE_BYTES = settings.MAX_IMAGE_MB * 1024 * 1024
LOW_CONF_THRESHOLD = settings.LOW_CONF_THRESHOLD
LONG_EDGE = settings.COMPRESS_LONG_EDGE

_gpu_lock = threading.Lock()
_preprocess_lock = threading.Lock()


# ============================================================================
# 与 main.py 完全一致的数据定义（保持单文件可独立加载，避免循环 import）
# ============================================================================
DISEASE_CLASSES = [
    {"id": 0, "name": "pumpkin_powdery_mildew", "name_cn": "南瓜白粉病", "crop_type": "南瓜"},
    {"id": 1, "name": "potato_healthy", "name_cn": "土豆健康叶片", "crop_type": "土豆"},
    {"id": 2, "name": "soybean_healthy", "name_cn": "大豆健康叶片", "crop_type": "大豆"},
    {"id": 3, "name": "citrus_greening", "name_cn": "柑橘黄龙病", "crop_type": "柑橘"},
    {"id": 4, "name": "raspberry_healthy", "name_cn": "树莓健康叶片", "crop_type": "树莓"},
    {"id": 5, "name": "peach_healthy", "name_cn": "桃子健康叶片", "crop_type": "桃子"},
    {"id": 6, "name": "peach_bacterial_shot_hole", "name_cn": "桃树细菌性穿孔病", "crop_type": "桃树"},
    {"id": 7, "name": "cherry_healthy", "name_cn": "樱桃健康叶片", "crop_type": "樱桃"},
    {"id": 8, "name": "cherry_powdery_mildew", "name_cn": "樱桃白粉病", "crop_type": "樱桃"},
    {"id": 9, "name": "corn_healthy", "name_cn": "玉米健康叶片", "crop_type": "玉米"},
    {"id": 10, "name": "corn_northern_leaf_blight", "name_cn": "玉米大斑病", "crop_type": "玉米"},
    {"id": 11, "name": "corn_gray_leaf_spot", "name_cn": "玉米灰斑病", "crop_type": "玉米"},
    {"id": 12, "name": "corn_rust", "name_cn": "玉米锈病", "crop_type": "玉米"},
    {"id": 13, "name": "bell_pepper_healthy", "name_cn": "甜椒健康叶片", "crop_type": "甜椒"},
    {"id": 14, "name": "bell_pepper_bacterial_spot", "name_cn": "甜椒细菌性斑点病", "crop_type": "甜椒"},
    {"id": 15, "name": "tomato_healthy", "name_cn": "番茄健康叶片", "crop_type": "番茄"},
    {"id": 16, "name": "tomato_leaf_mold", "name_cn": "番茄叶霉病", "crop_type": "番茄"},
    {"id": 17, "name": "tomato_leaf_spot", "name_cn": "番茄斑枯病", "crop_type": "番茄"},
    {"id": 18, "name": "tomato_early_blight", "name_cn": "番茄早疫病", "crop_type": "番茄"},
    {"id": 19, "name": "tomato_late_blight", "name_cn": "番茄晚疫病", "crop_type": "番茄"},
    {"id": 20, "name": "tomato_spider_mite", "name_cn": "番茄红蜘蛛虫害", "crop_type": "番茄"},
    {"id": 21, "name": "tomato_bacterial_spot", "name_cn": "番茄细菌性斑点病", "crop_type": "番茄"},
    {"id": 22, "name": "tomato_mosaic_virus", "name_cn": "番茄花叶病毒病", "crop_type": "番茄"},
    {"id": 23, "name": "tomato_target_spot", "name_cn": "番茄轮纹斑病", "crop_type": "番茄"},
    {"id": 24, "name": "tomato_tylcv", "name_cn": "番茄黄化曲叶病毒", "crop_type": "番茄"},
    {"id": 25, "name": "apple_healthy", "name_cn": "苹果健康叶片", "crop_type": "苹果"},
    {"id": 26, "name": "apple_alternaria_leaf_spot", "name_cn": "苹果斑点落叶病", "crop_type": "苹果"},
    {"id": 27, "name": "apple_rust", "name_cn": "苹果锈病", "crop_type": "苹果"},
    {"id": 28, "name": "apple_bitter_rot", "name_cn": "苹果黑腐病", "crop_type": "苹果"},
    {"id": 29, "name": "strawberry_healthy", "name_cn": "草莓健康叶片", "crop_type": "草莓"},
    {"id": 30, "name": "strawberry_leaf_scorch", "name_cn": "草莓叶焦病", "crop_type": "草莓"},
    {"id": 31, "name": "grape_healthy", "name_cn": "葡萄健康叶片", "crop_type": "葡萄"},
    {"id": 32, "name": "grape_downy_mildew", "name_cn": "葡萄霜霉病", "crop_type": "葡萄"},
    {"id": 33, "name": "grape_black_pox", "name_cn": "葡萄黑痘病", "crop_type": "葡萄"},
    {"id": 34, "name": "grape_black_rot", "name_cn": "葡萄黑麻疹病", "crop_type": "葡萄"},
    {"id": 35, "name": "blueberry_healthy", "name_cn": "蓝莓健康叶片", "crop_type": "蓝莓"},
    {"id": 36, "name": "potato_early_blight", "name_cn": "马铃薯早疫病", "crop_type": "马铃薯"},
    {"id": 37, "name": "potato_late_blight", "name_cn": "马铃薯晚疫病", "crop_type": "马铃薯"},
]

PREVENTION_DB = {
    "healthy": {
        "prevention_methods": ["保持田间清洁", "合理施肥增强抗性", "定期检查"],
        "chemical_controls": [],
        "biological_controls": [],
        "precautions": "无需用药，可喷施叶面肥增强抗病力",
    },
    "powdery_mildew": {
        "prevention_methods": ["选择抗病品种", "控制湿度", "增施磷钾肥"],
        "chemical_controls": ["三唑酮", "苯醚甲环唑", "硫磺悬浮剂"],
        "biological_controls": ["枯草芽孢杆菌", "木霉制剂"],
        "precautions": "注意轮换用药，避免抗药性产生",
    },
    "rust": {
        "prevention_methods": ["轮作换茬", "清除病残体", "通风降湿"],
        "chemical_controls": ["粉锈宁", "丙环唑", "氟硅唑"],
        "biological_controls": [],
        "precautions": "发病初期及时喷药，间隔7-10天连续防治",
    },
    "blight": {
        "prevention_methods": ["土壤消毒", "种子消毒", "合理灌溉", "加强通风"],
        "chemical_controls": ["恶霉灵", "甲霜灵", "霜霉威"],
        "biological_controls": ["哈茨木霉菌"],
        "precautions": "避免大水漫灌，发现病株立即拔除",
    },
    "leaf_spot": {
        "prevention_methods": ["及时清除病叶", "合理密植通风", "避免过度浇水"],
        "chemical_controls": ["多菌灵", "代森锰锌", "甲基托布津"],
        "biological_controls": ["枯草芽孢杆菌"],
        "precautions": "注意轮换用药，避免抗药性",
    },
    "bacterial_spot": {
        "prevention_methods": ["种子消毒", "轮作换茬", "控制田间湿度"],
        "chemical_controls": ["铜制剂", "农用链霉素"],
        "biological_controls": [],
        "precautions": "铜制剂注意用量，避免药害",
    },
    "virus": {
        "prevention_methods": ["防治蚜虫传毒", "选用无毒种子", "拔除病株"],
        "chemical_controls": ["病毒A", "嘧肽霉素", "氨基寡糖素"],
        "biological_controls": [],
        "precautions": "以预防为主，发现病株及时清除",
    },
    "mite": {
        "prevention_methods": ["保持田间湿度", "清除杂草", "保护天敌"],
        "chemical_controls": ["阿维菌素", "哒螨灵", "螺螨酯"],
        "biological_controls": ["捕食螨"],
        "precautions": "注意天敌保护，优先使用生物农药",
    },
    "greening": {
        "prevention_methods": ["使用无毒苗木", "防治柑橘木虱", "挖除病株"],
        "chemical_controls": ["吡虫啉", "噻虫嗪"],
        "biological_controls": [],
        "precautions": "黄龙病目前无法治愈，以预防为主",
    },
    "other": {
        "prevention_methods": ["加强田间管理", "及时咨询专家"],
        "chemical_controls": [],
        "biological_controls": [],
        "precautions": "建议拍照咨询当地植保部门",
    },
}


def _get_symptoms(disease_name: str) -> List[str]:
    symptom_map = {
        "powdery_mildew": ["叶片表面出现白色粉状物", "后期粉层变灰白色", "叶片卷曲黄化"],
        "rust": ["叶片出现橙黄色锈斑", "病斑隆起呈疱疹状", "严重时叶片枯死"],
        "blight": ["叶片出现暗褐色病斑", "病斑扩展迅速", "叶片腐烂"],
        "leaf_spot": ["叶片出现褐色或黑色斑点", "病斑圆形或不规则", "严重时穿孔"],
        "bacterial_spot": ["叶片出现水渍状小斑点", "病斑后期变成褐色", "周围有黄色晕圈"],
        "virus": ["叶片出现黄绿相间斑纹", "叶片皱缩畸形", "植株生长缓慢"],
        "mite": ["叶片正面出现黄白色小点", "严重时叶片变白", "叶片背面可见虫体"],
        "greening": ["叶片斑驳黄化", "叶片基部发黄", "果实畸形青果"],
        "healthy": ["叶片颜色正常", "无病斑虫害", "生长健壮"],
    }
    keywords = disease_name.lower().split("_")
    for key, symptoms in symptom_map.items():
        if key in keywords:
            return symptoms
    return ["叶片异常"]


def _get_danger_level(disease_name: str, confidence: float) -> str:
    high_risk_keywords = ["blight", "rust", "virus", "greening", "mite"]
    moderate_risk_keywords = ["powdery_mildew", "spot", "rot"]
    low_risk_keywords = ["healthy"]
    disease_lower = disease_name.lower()
    if any(k in disease_lower for k in low_risk_keywords):
        base_level = "low"
    elif any(k in disease_lower for k in high_risk_keywords):
        base_level = "high"
    elif any(k in disease_lower for k in moderate_risk_keywords):
        base_level = "moderate"
    else:
        base_level = "moderate"
    if base_level == "high" and confidence > 0.9:
        return "critical"
    if base_level == "high" and confidence > 0.8:
        return "high"
    if base_level == "moderate" and confidence > 0.85:
        return "high"
    if base_level == "low" and confidence < 0.8:
        return "moderate"
    return base_level


def _softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    shifted = x - np.max(x, axis=axis, keepdims=True)
    e = np.exp(shifted)
    return e / np.sum(e, axis=axis, keepdims=True)


class OnnxRecognitionService:
    """
    ONNX 真实模型推理服务
    与 MockRecognitionService 接口签名完全一致：
      - 属性：device, model_loaded
      - 方法：recognize(image_bytes, user_id) -> dict
    """

    def __init__(
        self,
        model_path: Optional[str] = None,
        class_mapping_path: Optional[str] = None,
        use_gpu: Optional[bool] = None,
        model_version: Optional[str] = None,
    ):
        self.model_path = model_path or settings.MODEL_PATH
        self.class_mapping_path = class_mapping_path or settings.CLASS_MAPPING_PATH
        self.use_gpu = use_gpu if use_gpu is not None else settings.USE_GPU
        self.model_version = model_version or settings.MODEL_VERSION
        self.device: str = "cpu"
        self.model_loaded: bool = False
        self._input_name: str = ""
        self._output_name: str = ""
        self._session: Optional[ort.InferenceSession] = None
        self._id_to_disease: Dict[int, Dict[str, str]] = {d["id"]: d for d in DISEASE_CLASSES}

        self._load_class_mapping()
        self._load_model()
        self._warmup()

    # ------------------------------------------------------------------
    # 内部初始化
    # ------------------------------------------------------------------
    def _choose_providers(self) -> List[str]:
        available = ort.get_available_providers()
        if self.use_gpu and "CUDAExecutionProvider" in available:
            self.device = "cuda"
            return ["CUDAExecutionProvider", "CPUExecutionProvider"]
        if "DmlExecutionProvider" in available:
            self.device = "directml"
            return ["DmlExecutionProvider", "CPUExecutionProvider"]
        self.device = "cpu"
        return ["CPUExecutionProvider"]

    def _load_class_mapping(self) -> None:
        if not os.path.exists(self.class_mapping_path):
            return
        try:
            with open(self.class_mapping_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            idx_map = data.get("idx_to_class", {})
            for str_idx, val in idx_map.items():
                idx = int(str_idx)
                if idx in self._id_to_disease:
                    if isinstance(val, dict):
                        self._id_to_disease[idx]["name_cn"] = val.get("name_cn", self._id_to_disease[idx]["name_cn"])
                        self._id_to_disease[idx]["crop_type"] = val.get("crop_type", self._id_to_disease[idx]["crop_type"])
                        self._id_to_disease[idx]["name"] = val.get("name", self._id_to_disease[idx]["name"])
                    elif isinstance(val, str):
                        self._id_to_disease[idx]["name_cn"] = val
        except Exception:
            pass

    def _load_model(self) -> None:
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"ONNX 模型不存在: {self.model_path}")
        providers = self._choose_providers()
        sess_opts = ort.SessionOptions()
        sess_opts.intra_op_num_threads = 2
        sess_opts.inter_op_num_threads = 2
        sess_opts.log_severity_level = 3
        try:
            self._session = ort.InferenceSession(self.model_path, sess_opts, providers=providers)
        except Exception as e:
            if self.device != "cpu":
                self.device = "cpu"
                self._session = ort.InferenceSession(self.model_path, sess_opts, providers=["CPUExecutionProvider"])
            else:
                raise e
        actual_provider = self._session.get_providers()[0]
        if "CUDA" in actual_provider:
            self.device = "cuda"
        elif "Dml" in actual_provider:
            self.device = "directml"
        else:
            self.device = "cpu"
        inputs = self._session.get_inputs()
        outputs = self._session.get_outputs()
        self._input_name = inputs[0].name
        self._output_name = outputs[0].name
        self.model_loaded = True

    def _warmup(self) -> None:
        dummy = np.zeros((1, 3, *_EXPECTED_INPUT_SIZE), dtype=np.float32)
        self._inference(dummy)

    # ------------------------------------------------------------------
    # 推理流水线
    # ------------------------------------------------------------------
    def _validate_size(self, image_bytes: bytes) -> None:
        if len(image_bytes) > MAX_IMAGE_BYTES:
            kb = len(image_bytes) // 1024
            raise ValueError(f"图片过大({kb}KB)，请压缩至 {settings.MAX_IMAGE_MB}MB 以内")

    def _preprocess_image(self, image_bytes: bytes) -> np.ndarray:
        """
        与 train_model.py  transforms 严格逐行对齐：
          Image.open().convert("RGB")
          Resize((224, 224))            <- 注意是(H,W)元组，不是单值 224
          ToTensor()                    <- /255 + (H,W,C) -> (C,H,W)
          Normalize(mean=[0.485,0.456,0.406], std=[0.229,0.224,0.225])
          batch维                       <- (1, 3, 224, 224), float32
        """
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        if max(img.size) > LONG_EDGE:
            ratio = LONG_EDGE / max(img.size)
            new_size = (int(img.size[0] * ratio), int(img.size[1] * ratio))
            img = img.resize(new_size, Image.BILINEAR)
        img = img.resize(_EXPECTED_INPUT_SIZE, Image.BILINEAR)
        arr = np.array(img, dtype=np.float32) / 255.0
        arr = np.transpose(arr, (2, 0, 1))
        arr = (arr - _TRAIN_MEAN) / _TRAIN_STD
        arr = np.expand_dims(arr, axis=0)
        return arr.astype(np.float32, copy=False)

    def _inference(self, tensor: np.ndarray) -> np.ndarray:
        if self._session is None:
            raise RuntimeError("模型未加载")
        if self.device == "cuda":
            with _gpu_lock:
                out = self._session.run([self._output_name], {self._input_name: tensor})
        else:
            with _preprocess_lock:
                out = self._session.run([self._output_name], {self._input_name: tensor})
        return out[0]

    def _postprocess(self, logits: np.ndarray) -> Dict[str, Any]:
        logits = np.asarray(logits).reshape(-1)
        probs = _softmax(logits)
        top_idx = int(np.argmax(probs))
        confidence = float(probs[top_idx])
        return {"pred_idx": top_idx, "confidence": confidence, "logits": logits, "probs": probs}

    # ------------------------------------------------------------------
    # 对外主接口
    # ------------------------------------------------------------------
    def recognize(self, image_bytes: bytes, user_id: Optional[str] = None) -> Dict[str, Any]:
        self._validate_size(image_bytes)
        request_id = f"rec_{uuid.uuid4().hex[:16]}"
        start = time.perf_counter()
        tensor = self._preprocess_image(image_bytes)
        logits = self._inference(tensor)
        pred = self._postprocess(logits)
        latency_ms = int((time.perf_counter() - start) * 1000)
        return self._enrich_result(
            request_id=request_id,
            user_id=user_id or f"user_{uuid.uuid4().hex[:10]}",
            pred_idx=pred["pred_idx"],
            confidence=pred["confidence"],
            latency_ms=latency_ms,
        )

    # ------------------------------------------------------------------
    # 结果组装（与 MockRecognitService 保持字段完全一致）
    # ------------------------------------------------------------------
    def _enrich_result(
        self,
        *,
        request_id: str,
        user_id: str,
        pred_idx: int,
        confidence: float,
        latency_ms: int,
    ) -> Dict[str, Any]:
        if confidence < LOW_CONF_THRESHOLD or pred_idx not in self._id_to_disease:
            disease_key = "other"
            prevention = PREVENTION_DB[disease_key]
            return {
                "id": request_id,
                "userId": user_id,
                "imageUrl": f"/uploads/{request_id}.jpg",
                "cropType": "未知",
                "diseaseName": "无法识别",
                "diseaseId": -1,
                "confidence": round(confidence, 4),
                "dangerLevel": "low",
                "status": "completed",
                "description": (
                    f"图片置信度过低({confidence:.0%} < {int(LOW_CONF_THRESHOLD * 100)}%)，"
                    "请上传清晰、正对叶片的图片（叶片占主体/光线充足/无严重模糊）"
                ),
                "symptoms": [
                    "⚠️ 无法确认",
                    "请确保：叶片占图片主体",
                    "光线充足，避开强光与背光",
                    "避免严重模糊或非叶片图片",
                ],
                "suggestion": {
                    "suggestionId": f"sug_low_conf_{request_id[-8:]}",
                    "diseaseName": "无法识别",
                    "preventionMethods": prevention["prevention_methods"],
                    "chemicalControls": prevention["chemical_controls"],
                    "biologicalControls": prevention["biological_controls"],
                    "precautions": f"置信度不足 {int(LOW_CONF_THRESHOLD * 100)}%，请勿根据识别结果盲目用药（推理耗时 {latency_ms}ms）",
                },
                "createdAt": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            }

        disease = self._id_to_disease[pred_idx]
        disease_en_name = disease["name"]
        disease_key = disease_en_name.split("_")[-1]
        prevention = PREVENTION_DB.get(disease_key, PREVENTION_DB["other"])
        symptoms = _get_symptoms(disease_en_name)
        danger_level = _get_danger_level(disease_en_name, confidence)
        return {
            "id": request_id,
            "userId": user_id,
            "imageUrl": f"/uploads/{request_id}.jpg",
            "cropType": disease["crop_type"],
            "diseaseName": disease["name_cn"],
            "diseaseId": disease["id"],
            "confidence": round(confidence, 4),
            "dangerLevel": danger_level,
            "status": "completed",
            "description": f"{disease['name_cn']}（置信度 {confidence:.2%}）",
            "symptoms": symptoms,
            "suggestion": {
                "suggestionId": f"sug_{uuid.uuid4().hex[:12]}",
                "diseaseName": disease["name_cn"],
                "preventionMethods": prevention["prevention_methods"],
                "chemicalControls": prevention["chemical_controls"],
                "biologicalControls": prevention["biological_controls"],
                "precautions": prevention["precautions"],
            },
            "createdAt": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
