"""
防治建议来源策略（Strategy 模式）
  SUGGESTION_SOURCE=local  -> Python 本地硬编码 PREVENTION_DB（Phase1 默认）
  SUGGESTION_SOURCE=db     -> 回调 Java 后端接口（Phase2 启用；失败自动降级 local）
"""
from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from config import settings

logger = logging.getLogger(__name__)

PREVENTION_DB: Dict[str, Dict[str, Any]] = {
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


class SuggestionProvider(ABC):
    @abstractmethod
    def get(
        self,
        *,
        disease_en_name: str,
        disease_id: int,
        disease_cn_name: str,
    ) -> Dict[str, Any]:
        """返回结构对齐 PREVENTION_DB 的值：
        {prevention_methods, chemical_controls, biological_controls, precautions}
        """


class LocalSuggestionProvider(SuggestionProvider):
    """Phase 1 默认：本地硬编码 PREVENTION_DB"""

    def get(self, *, disease_en_name: str, **_: Any) -> Dict[str, Any]:
        key = disease_en_name.split("_")[-1]
        return dict(PREVENTION_DB.get(key, PREVENTION_DB["other"]))


class JavaDbSuggestionProvider(SuggestionProvider):
    """
    Phase 2 启用：回调 Java 后端病害详情接口。
    Phase 1 只要实现了骨架 + 自动降级链路即可，不必强制 Java 接口存在。
    """

    TIMEOUT_SEC: float = 2.0

    def get(self, *, disease_en_name: str, disease_id: int, disease_cn_name: str, **_: Any) -> Dict[str, Any]:
        try:
            import requests  # 延迟 import，本地模式不强制装 requests
        except ImportError:
            logger.debug("requests 未安装，Java DB 建议源降级为 local")
            return LocalSuggestionProvider().get(
                disease_en_name=disease_en_name,
                disease_id=disease_id,
                disease_cn_name=disease_cn_name,
            )
        url = f"{settings.JAVA_BACKEND_URL}/api/recognitions/disease/{disease_id}"
        try:
            resp = requests.get(url, timeout=self.TIMEOUT_SEC)
            if resp.status_code == 200:
                payload = resp.json()
                data = payload.get("data") or payload
                if isinstance(data, dict):
                    return self._normalize(data)
        except Exception as e:  # noqa: BLE001
            logger.warning(f"从 Java 拉取建议失败（disease_id={disease_id}）：{e}，降级本地")
        return LocalSuggestionProvider().get(
            disease_en_name=disease_en_name,
            disease_id=disease_id,
            disease_cn_name=disease_cn_name,
        )

    @staticmethod
    def _normalize(data: Dict[str, Any]) -> Dict[str, Any]:
        def _as_list(key: str) -> list:
            val = data.get(key, [])
            if val is None:
                return []
            if isinstance(val, (list, tuple)):
                return list(val)
            if isinstance(val, str):
                return [s for s in val.split("|") if s]
            return []

        return {
            "prevention_methods": _as_list("preventionMethods") or _as_list("prevention_methods"),
            "chemical_controls": _as_list("chemicalControls") or _as_list("chemical_controls"),
            "biological_controls": _as_list("biologicalControls") or _as_list("biological_controls"),
            "precautions": str(data.get("precautions") or PREVENTION_DB["other"]["precautions"]),
        }


def build_suggestion_provider(source: Optional[str] = None) -> SuggestionProvider:
    src = (source or settings.SUGGESTION_SOURCE).lower()
    if src == "db":
        return JavaDbSuggestionProvider()
    return LocalSuggestionProvider()
