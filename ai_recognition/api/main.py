# AgriApp 2.1 - 病虫害识别模块 (ai_recognition)
# 符合总项目字段规范，对应《AgriApp2.1-字段清单.md》第七章

"""
病虫害识别 API 服务
- 封装在 ai_recognition 单层文件夹内
- 字段对齐总项目第七章病虫害识别模块规范
- 支持模式切换：RECOGNITION_MODE=mock | onnx
  * onnx 加载失败自动回退 mock，保证服务可用
  * POST /model/reload 热更模型，无需重启
- 四道稳定性防线（详见 inference_service.py）
"""

import asyncio
import base64
import io
import os
import traceback
import uuid
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any, Dict, List, Optional

import numpy as np
from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from PIL import Image

from config import settings
from logger import ai_logger, log_event
from suggestion_provider import build_suggestion_provider

# ============================================================================
# 并发控制（CPU/GPU 通用）
# ============================================================================
_concurrency_sem = asyncio.Semaphore(settings.MAX_CONCURRENCY)
_total_requests: int = 0
_low_conf_rejects: int = 0
_total_latency_ms: int = 0

# ============================================================================
# 38类病虫害定义（对齐总项目规范）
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


# ============================================================================
# 请求/响应模型（对齐总项目第七章字段规范）
# ============================================================================
class ControlSuggestionResponse(BaseModel):
    suggestionId: str = Field(..., description="建议ID")
    diseaseName: str = Field(..., description="病虫害名称")
    preventionMethods: List[str] = Field(default_factory=list, description="预防方法")
    chemicalControls: List[str] = Field(default_factory=list, description="化学防治")
    biologicalControls: List[str] = Field(default_factory=list, description="生物防治")
    precautions: str = Field(..., description="注意事项")


class RecognitionResponse(BaseModel):
    """
    注意：RecognitionResultDTO 字段契约不得更改，新增字段只能 append。
    Java 端 Jackson FAIL_ON_UNKNOWN_PROPERTIES=false 容忍新增字段。
    """
    id: str = Field(..., description="主键ID")
    userId: str = Field(..., description="用户ID")
    imageUrl: str = Field(..., description="图片URL")
    cropType: str = Field(..., description="作物类型")
    diseaseName: str = Field(..., description="病虫害名称")
    diseaseId: int = Field(..., description="病害类别ID（0-37 / -1=无法识别）")
    confidence: float = Field(..., ge=0.0, le=1.0, description="置信度")
    dangerLevel: str = Field(..., description="危险等级：low/moderate/high/critical")
    status: str = Field(default="completed", description="状态")
    description: str = Field(..., description="描述")
    symptoms: List[str] = Field(default_factory=list, description="症状列表")
    suggestion: ControlSuggestionResponse = Field(..., description="防治建议")
    createdAt: str = Field(..., description="创建时间")
    schemaVersion: Optional[str] = Field(default="1.0", description="契约版本号（新增字段时自增）")


class HealthResponse(BaseModel):
    """原有 3 字段保留（Java 端契约），extra 字段由监控系统读取"""
    status: str
    model_loaded: bool
    device: str
    extra: Optional[Dict[str, Any]] = Field(default=None, description="运维扩展字段，Java端忽略")


class ClassListItem(BaseModel):
    id: int
    name: str
    name_cn: str
    crop_type: str


class ModelReloadRequest(BaseModel):
    model_path: Optional[str] = Field(default=None, description="不传则重载当前路径的新版本")
    class_mapping_path: Optional[str] = None
    use_gpu: Optional[bool] = None
    model_version: Optional[str] = None


# ============================================================================
# Mock 识别服务（RECOGNITION_MODE=mock 时使用）
# ============================================================================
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
    for key, syms in symptom_map.items():
        if key in keywords:
            return syms
    return ["叶片异常"]


def _get_danger_level(disease_name: str, confidence: float) -> str:
    high_risk = ["blight", "rust", "virus", "greening", "mite"]
    moderate_risk = ["powdery_mildew", "spot", "rot"]
    low_risk = ["healthy"]
    dn = disease_name.lower()
    if any(k in dn for k in low_risk):
        base = "low"
    elif any(k in dn for k in high_risk):
        base = "high"
    elif any(k in dn for k in moderate_risk):
        base = "moderate"
    else:
        base = "moderate"
    if base == "high" and confidence > 0.9:
        return "critical"
    if base == "high" and confidence > 0.8:
        return "high"
    if base == "moderate" and confidence > 0.85:
        return "high"
    if base == "low" and confidence < 0.8:
        return "moderate"
    return base


class MockRecognitionService:
    def __init__(self):
        self.device = "cpu"
        self.model_loaded = False
        self.model_version = settings.MODEL_VERSION
        ai_logger.info("Mock识别服务初始化（当前阶段不连接MySQL）")

    def recognize(self, image_bytes: bytes, user_id: Optional[str] = None) -> Dict[str, Any]:
        import random

        request_id = f"rec_{uuid.uuid4().hex[:16]}"
        disease = random.choice(DISEASE_CLASSES)
        confidence = round(random.uniform(0.75, 0.99), 4)
        suggestion_provider = build_suggestion_provider()
        prev = suggestion_provider.get(
            disease_en_name=disease["name"],
            disease_id=disease["id"],
            disease_cn_name=disease["name_cn"],
        )
        suggestion = ControlSuggestionResponse(
            suggestionId=f"sug_{uuid.uuid4().hex[:12]}",
            diseaseName=disease["name_cn"],
            preventionMethods=prev["prevention_methods"],
            chemicalControls=prev["chemical_controls"],
            biologicalControls=prev["biological_controls"],
            precautions=prev["precautions"],
        )
        symptoms = _get_symptoms(disease["name"])
        danger_level = _get_danger_level(disease["name"], confidence)
        return {
            "id": request_id,
            "userId": user_id if user_id else "mock_user_id",
            "imageUrl": f"/uploads/{request_id}.jpg",
            "cropType": disease["crop_type"],
            "diseaseName": disease["name_cn"],
            "diseaseId": disease["id"],
            "confidence": confidence,
            "dangerLevel": danger_level,
            "status": "completed",
            "description": f"[Mock] {disease['name_cn']}（置信度 {confidence:.2%}）",
            "symptoms": symptoms,
            "suggestion": suggestion.model_dump(),
            "createdAt": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
        }


recognition_service: Optional[Any] = None


# ============================================================================
# 生命周期管理 + 模式切换 + 失败自动回退
# ============================================================================
def _build_onnx_service_or_fallback(
    *,
    model_path: Optional[str] = None,
    class_mapping_path: Optional[str] = None,
    use_gpu: Optional[bool] = None,
    model_version: Optional[str] = None,
):
    try:
        from inference_service import OnnxRecognitionService

        return OnnxRecognitionService(
            model_path=model_path or settings.MODEL_PATH,
            class_mapping_path=class_mapping_path or settings.CLASS_MAPPING_PATH,
            use_gpu=use_gpu if use_gpu is not None else settings.USE_GPU,
            model_version=model_version or settings.MODEL_VERSION,
        )
    except Exception as e:  # noqa: BLE001
        log_event(
            40,
            f"ONNX 加载失败，自动回退 Mock：{e}",
            event="model_load_fallback",
            model_ver=settings.MODEL_VERSION,
        )
        return MockRecognitionService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global recognition_service
    mode = settings.RECOGNITION_MODE
    if mode == "onnx":
        recognition_service = _build_onnx_service_or_fallback()
        if getattr(recognition_service, "model_loaded", False):
            log_event(
                20,
                "真实模型推理服务初始化成功",
                event="service_start",
                model_ver=getattr(recognition_service, "model_version", settings.MODEL_VERSION),
                device=getattr(recognition_service, "device", "-"),
            )
        else:
            log_event(30, "ONNX 模式启动但实际回退为 Mock（检查模型文件路径）", event="service_start")
    else:
        recognition_service = MockRecognitionService()
        log_event(20, "病虫害识别服务初始化完成（Mock模式）", event="service_start")
    yield
    recognition_service = None


app = FastAPI(
    title="AgriApp 2.1 - 病虫害识别API",
    description="农业病虫害图像识别服务，对齐总项目字段规范",
    version="1.0.0",
    lifespan=lifespan,
)

CORS_ORIGINS = os.getenv("AI_RECOGNITION_CORS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS if CORS_ORIGINS != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def catch_exceptions_middleware(request, call_next):
    try:
        return await call_next(request)
    except HTTPException:
        raise
    except Exception as e:
        tb = traceback.format_exc()
        print(f"\n===== UNHANDLED EXCEPTION =====")
        print(f"Path: {request.url.path}")
        print(f"Error: {type(e).__name__}: {e}")
        print(tb)
        print(f"===============================\n")
        raise HTTPException(status_code=500, detail=f"Internal error: {type(e).__name__}: {str(e)[:200]}")


# ============================================================================
# 两阶段图像压缩流水线（入口统一调用）
# ============================================================================
def compress_image_pipeline(image_bytes: bytes) -> bytes:
    """
    两阶段压缩（Phase 1 稳定性防线 ②）：
      1. 长边先缩到 settings.COMPRESS_LONG_EDGE（默认 640）
      2. JPEG 质量 92→85→75→60 分级下降，直到 <=500KB
    """
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    except Exception:
        return image_bytes
    long_edge = settings.COMPRESS_LONG_EDGE
    if max(img.size) > long_edge:
        ratio = long_edge / max(img.size)
        img = img.resize((int(img.size[0] * ratio), int(img.size[1] * ratio)), Image.BILINEAR)
    out = io.BytesIO()
    for q in (92, 85, 75, 60):
        out.seek(0)
        out.truncate()
        img.save(out, format="JPEG", quality=q)
        if out.tell() <= 500 * 1024:
            break
    return out.getvalue()


MAX_IMAGE_BYTES = settings.MAX_IMAGE_MB * 1024 * 1024


def _validate_image(image_bytes: bytes) -> None:
    if len(image_bytes) > MAX_IMAGE_BYTES:
        kb = len(image_bytes) // 1024
        raise HTTPException(status_code=413, detail=f"图片过大（{kb}KB），请压缩至 {settings.MAX_IMAGE_MB}MB 以内")


ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/jpg", "image/bmp", "image/webp"}


def _do_recognize_sync(image_bytes: bytes, user_id: Optional[str]) -> Dict[str, Any]:
    """同步块：放到线程池里避免阻塞事件循环 + 被并发信号量包裹"""
    global _total_requests, _low_conf_rejects, _total_latency_ms
    import time

    t0 = time.perf_counter()
    result = recognition_service.recognize(image_bytes, user_id=user_id)
    latency_ms = int((time.perf_counter() - t0) * 1000)
    _total_requests += 1
    _total_latency_ms += latency_ms
    if int(result.get("diseaseId", -2)) == -1:
        _low_conf_rejects += 1
    return result


# ============================================================================
# 路由
# ============================================================================
@app.get("/", tags=["首页"])
async def root():
    return {
        "message": "AgriApp 2.1 - 病虫害识别API",
        "version": "1.0.0",
        "mode": settings.RECOGNITION_MODE,
        "schemaVersion": "1.0",
    }


@app.get("/health", response_model=HealthResponse, tags=["健康检查"])
async def health_check():
    avg_latency_ms = 0
    if _total_requests > 0:
        avg_latency_ms = int(_total_latency_ms / _total_requests)
    reject_pct = 0.0
    if _total_requests > 0:
        reject_pct = round(100.0 * _low_conf_rejects / _total_requests, 2)
    return HealthResponse(
        status="healthy" if recognition_service else "degraded",
        model_loaded=getattr(recognition_service, "model_loaded", False) if recognition_service else False,
        device=getattr(recognition_service, "device", "unknown") if recognition_service else "unknown",
        extra={
            "mode": settings.RECOGNITION_MODE,
            "model_version": getattr(recognition_service, "model_version", settings.MODEL_VERSION),
            "model_path": settings.MODEL_PATH,
            "class_mapping_path": settings.CLASS_MAPPING_PATH,
            "suggestion_source": settings.SUGGESTION_SOURCE,
            "max_concurrency": settings.MAX_CONCURRENCY,
            "low_conf_threshold": settings.LOW_CONF_THRESHOLD,
            "max_image_mb": settings.MAX_IMAGE_MB,
            "compress_long_edge": settings.COMPRESS_LONG_EDGE,
            "avg_latency_ms": avg_latency_ms,
            "total_requests": _total_requests,
            "low_conf_reject_rate_pct": reject_pct,
        },
    )


@app.post("/model/reload", tags=["运维"])
async def reload_model(req: ModelReloadRequest):
    """热更新模型：原子替换 recognition_service 引用，无 downtime"""
    global recognition_service
    if settings.RECOGNITION_MODE == "mock":
        return {
            "status": "skipped",
            "reason": "当前为 mock 模式，无需重载；先在 .env 中设置 RECOGNITION_MODE=onnx",
        }
    new_svc = _build_onnx_service_or_fallback(
        model_path=req.model_path,
        class_mapping_path=req.class_mapping_path,
        use_gpu=req.use_gpu,
        model_version=req.model_version,
    )
    recognition_service = new_svc
    log_event(
        20,
        "模型热更新完成",
        event="model_reload",
        model_ver=getattr(new_svc, "model_version", settings.MODEL_VERSION),
        device=getattr(new_svc, "device", "-"),
    )
    return {
        "status": "ok",
        "new_model": req.model_path or settings.MODEL_PATH,
        "device": getattr(new_svc, "device", "unknown"),
        "model_loaded": getattr(new_svc, "model_loaded", False),
    }


@app.post("/recognize", response_model=RecognitionResponse, tags=["识别"])
async def recognize_disease(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(..., description="农作物叶片图像"),
    userId: Optional[str] = Form(default=None),
):
    if recognition_service is None:
        raise HTTPException(status_code=503, detail="服务未初始化")
    if file.content_type and file.content_type.lower() not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=400, detail=f"不支持的图片格式: {file.content_type}（支持 JPEG/PNG/BMP/WEBP）")
    try:
        image_bytes = await file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"图片读取失败(step1): {e}")
    try:
        _validate_image(image_bytes)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"图片校验失败(step2): {e}")
    try:
        if len(image_bytes) > 500 * 1024:
            image_bytes = compress_image_pipeline(image_bytes)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"图片压缩失败(step3): {e}")

    try:
        async with _concurrency_sem:
            result = await asyncio.to_thread(_do_recognize_sync, image_bytes, userId)
    except HTTPException:
        raise
    except Exception as e:
        tb = traceback.format_exc()
        print(f"\n===== RECOGNIZE INFERENCE ERROR =====")
        print(f"userId={userId}, img_bytes={len(image_bytes)}")
        print(f"{type(e).__name__}: {e}")
        print(tb)
        print(f"=====================================\n")
        raise HTTPException(status_code=500, detail=f"推理失败: {type(e).__name__}: {str(e)[:300]}")

    try:
        resp = RecognitionResponse(**result)
    except Exception as e:
        tb = traceback.format_exc()
        print(f"\n===== RESPONSE VALIDATION ERROR =====")
        print(f"Result keys: {list(result.keys()) if isinstance(result, dict) else type(result)}")
        print(f"{type(e).__name__}: {e}")
        print(tb)
        print(f"=====================================\n")
        raise HTTPException(status_code=500, detail=f"响应构建失败: {type(e).__name__}: {str(e)[:300]}")
    return resp


@app.post("/recognize/base64", response_model=RecognitionResponse, tags=["识别"])
async def recognize_disease_base64(data: Dict[str, str]):
    if recognition_service is None:
        raise HTTPException(status_code=503, detail="服务未初始化")
    try:
        image_data = data.get("image", "")
        if not image_data:
            raise HTTPException(status_code=400, detail="缺少image字段")
        if "," in image_data:
            image_data = image_data.split(",", 1)[1]
        image_bytes = base64.b64decode(image_data)
        _validate_image(image_bytes)
        if len(image_bytes) > 500 * 1024:
            image_bytes = compress_image_pipeline(image_bytes)
    except HTTPException:
        raise
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"Base64 解码失败: {e}")
    async with _concurrency_sem:
        result = await asyncio.to_thread(_do_recognize_sync, image_bytes, data.get("userId"))
    return RecognitionResponse(**result)


@app.get("/classes", response_model=List[ClassListItem], tags=["分类"])
async def get_disease_classes():
    return [
        ClassListItem(
            id=d["id"],
            name=d["name"],
            name_cn=d["name_cn"],
            crop_type=d["crop_type"],
        )
        for d in DISEASE_CLASSES
    ]


@app.get("/prevention/{disease_name}", tags=["防治"])
async def get_prevention_advice(disease_name: str):
    suggestion_provider = build_suggestion_provider()
    for disease in DISEASE_CLASSES:
        if disease["name"] == disease_name or disease["name_cn"] == disease_name:
            prev = suggestion_provider.get(
                disease_en_name=disease["name"],
                disease_id=disease["id"],
                disease_cn_name=disease["name_cn"],
            )
            return {
                "disease": disease_name,
                "prevention_methods": prev["prevention_methods"],
                "chemical_controls": prev["chemical_controls"],
                "biological_controls": prev["biological_controls"],
                "precautions": prev["precautions"],
                "source": settings.SUGGESTION_SOURCE,
            }
    raise HTTPException(status_code=404, detail=f"未找到病害: {disease_name}")


if __name__ == "__main__":
    import uvicorn

    log_event(
        20,
        f"启动病虫害识别服务: http://{settings.HOST}:{settings.PORT} | mode={settings.RECOGNITION_MODE}",
        event="server_start",
        model_ver=settings.MODEL_VERSION,
    )
    uvicorn.run(app, host=settings.HOST, port=settings.PORT, log_level=settings.LOG_LEVEL.lower())
