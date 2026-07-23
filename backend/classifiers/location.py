from dataclasses import dataclass
import re


@dataclass(frozen=True)
class LocationResult:
    is_shanghai: bool
    location_confidence: float
    normalized_location: str
    evidence_text: str


class ShanghaiLocationClassifier:
    district_keywords = [
        "浦东",
        "徐汇",
        "闵行",
        "嘉定",
        "临港",
        "张江",
        "漕河泾",
        "松江",
        "青浦",
        "杨浦",
        "黄浦",
        "静安",
        "普陀",
        "长宁",
        "虹口",
        "宝山",
        "金山",
        "奉贤",
        "崇明",
    ]

    def classify(self, fields: dict[str, str | None]) -> LocationResult:
        text = " ".join(str(fields.get(key) or "") for key in ["locations_raw", "job_title", "job_description", "job_requirements", "page_context"])
        if re.search(r"远程|remote", text, re.I):
            return LocationResult(False, 0.65, "远程", "远程岗位")
        district = next((kw for kw in self.district_keywords if kw in text), "")
        if district:
            return LocationResult(True, 0.95, f"上海-{district}", district)
        if re.search(r"上海|Shanghai|上海市", text, re.I):
            if re.search(r"上海[、/,\s]+(北京|深圳|广州|杭州|苏州)|(北京|深圳|广州|杭州|苏州)[、/,\s]+上海", text):
                return LocationResult(True, 0.78, "上海/多地可选", "上海多地可选")
            return LocationResult(True, 0.9, "上海", "上海")
        if re.search(r"全国|多地|总部轮岗", text):
            return LocationResult(False, 0.35, "地点未明确", "项目覆盖多地但岗位地点未明确")
        return LocationResult(False, 0.0, "未知", "未发现上海证据")
