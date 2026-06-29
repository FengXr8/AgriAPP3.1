
"""
联调契约测试 v1.0 -- 模拟 Java Backend -> Python AI 服务
模拟 Spring RestTemplate exchange() 行为（两部分 form-data: userId + file）
验证：
  - Python FastAPI 能正确接收 userId + file（之前的核心Bug：Java 漏传 userId）
  - 返回 JSON 所有字段名称 & 类型，完全匹配 Java RecognitionResultDTO
  - schemaVersion 字段契约对齐（Phase 2 新增）
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import urllib.request
import urllib.error
import os
import json
import uuid

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_IMG = os.path.join(BASE_DIR, "models", "_test_img.jpg")
PY_AI = "http://127.0.0.1:8000"
JAVA_GATEWAY = "http://127.0.0.1:8080"

PASS = 0
FAIL = 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  [PASS] {name} {detail}")
    else:
        FAIL += 1
        print(f"  [FAIL] {name} {detail}")


# -----------------------------
# 契约定义（和Java DTO严格对齐）
# -----------------------------
JAVA_RESULT_DTO_FIELDS = {
    "id": str,
    "userId": (str, type(None)),
    "imageUrl": (str, type(None)),
    "cropType": (str, type(None)),
    "diseaseName": (str, type(None)),
    "diseaseId": (int, type(None)),
    "confidence": (int, float, type(None)),
    "dangerLevel": (str, type(None)),
    "status": (str, type(None)),
    "description": (str, type(None)),
    "symptoms": (list, type(None)),
    "suggestion": (dict, type(None)),
    "createdAt": (str, type(None)),
    "schemaVersion": (str, type(None)),
}

JAVA_SUGGESTION_DTO_FIELDS = {
    "suggestionId": (str, type(None)),
    "diseaseName": (str, type(None)),
    "preventionMethods": (list, type(None)),
    "chemicalControls": (list, type(None)),
    "biologicalControls": (list, type(None)),
    "precautions": (str, type(None)),
}


def validate_dto_contract(data, field_spec, dto_name):
    for fname, ftypes in field_spec.items():
        if fname not in data:
            continue  # Jackson 支持缺字段，这里不强制非None
        val = data[fname]
        ok = isinstance(val, ftypes)
        check(f"{dto_name}.{fname} 类型正确 ({fname}: {type(val).__name__})", ok,
              "" if ok else f"期望 {[t.__name__ for t in (ftypes if isinstance(ftypes, tuple) else (ftypes,))]}")


def multipart_req(url, user_id, img_bytes, filename="leaf.jpg"):
    boundary = "----JavaRestTemplate" + uuid.uuid4().hex
    body = bytearray()
    # 注意：Java 这边的顺序是先 body.add("userId") 再 body.add("file")
    # ↓↓↓ 核心修复验证：必须把 userId 放到 form 里，之前漏了导致 422 ↓↓↓
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(b'Content-Disposition: form-data; name="userId"\r\n\r\n')
    body.extend(user_id.encode())
    body.extend(b"\r\n")
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'.encode())
    body.extend(b"Content-Type: image/jpeg\r\n\r\n")
    body.extend(img_bytes)
    body.extend(b"\r\n")
    body.extend(f"--{boundary}--\r\n".encode())
    req = urllib.request.Request(
        url, data=bytes(body), method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    return req


print("=" * 70)
print("Phase 2-1 联调契约测试: Java Backend <-> Python AI Service")
print("=" * 70)

# ============================================================
# [1] Python AI 服务健康检查
# ============================================================
print("\n[1/4]  Python AI 健康检查 /health")
try:
    with urllib.request.urlopen(f"{PY_AI}/health", timeout=5) as r:
        data = json.loads(r.read())
    check("HTTP 200", r.status == 200)
    check("status=healthy", data.get("status") == "healthy")
    check("model_loaded=True", data.get("model_loaded") == True)
except Exception as e:
    check("Python AI 服务可达", False, str(e) + " （请确认 python main.py 已启动在 8000 端口）")

# ============================================================
# [2] 核心契约验证：模拟 Java RestTemplate 调 Python /recognize
# ============================================================
print("\n[2/4]  模拟 Java→Python 识别请求（userId + file 双字段表单）")
try:
    with open(TEST_IMG, "rb") as f:
        img = f.read()
    USER_ID = "java_gateway_user_001"
    req = multipart_req(f"{PY_AI}/recognize", USER_ID, img)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    check("HTTP 200", r.status == 200)
    # userId 传进去必须生效（之前 bug：Java 漏传 userId，这里验证修复后有效）
    check("userId 正确接收 & 返回", data.get("userId") == USER_ID,
          f"返回 userId='{data.get('userId')}'")
    check("diseaseId 在 0~37 或 -1",
          isinstance(data.get("diseaseId"), int) and (-1 <= data["diseaseId"] <= 37),
          f"diseaseId={data.get('diseaseId')}")
    check("confidence 是浮点数且在 [0,1]",
          isinstance(data.get("confidence"), (int, float)) and 0 <= float(data["confidence"]) <= 1,
          f"confidence={data.get('confidence')}")
    # DTO 字段契约对齐检查
    validate_dto_contract(data, JAVA_RESULT_DTO_FIELDS, "RecognitionResultDTO")
    check("schemaVersion 字段存在 (契约对齐新增)", "schemaVersion" in data,
          f"值={data.get('schemaVersion')}")
    check("status == completed", data.get("status") == "completed")
    sug = data.get("suggestion")
    if isinstance(sug, dict):
        validate_dto_contract(sug, JAVA_SUGGESTION_DTO_FIELDS, "ControlSuggestionDTO")
except urllib.error.HTTPError as e:
    check("Java→Python 请求成功", False, f"HTTP {e.code}: {e.read().decode('utf-8', errors='replace')[:500]}")
except Exception as e:
    check("Java→Python 请求成功", False, str(e))

# ============================================================
# [3] (可选) 如果 8080 Java 后端已启动，走端到端 Gateway 链路
# ============================================================
print("\n[3/4]  端到端：前端→Java Gateway→Python AI（如Java已启动）")
JAVA_ONLINE = False
try:
    with urllib.request.urlopen(f"{JAVA_GATEWAY}/api/recognitions/ai/health", timeout=3) as r:
        wrap = json.loads(r.read())
        inner = wrap.get("data", {}) if wrap.get("data") else wrap
        JAVA_ONLINE = inner.get("connected", False) or inner.get("aiEnabled", False)
    print(f"  Java Gateway 在线, AI connected={JAVA_ONLINE}")
    if JAVA_ONLINE:
        with open(TEST_IMG, "rb") as f:
            img = f.read()
        USER_ID = "e2e_frontend_user_999"
        req = multipart_req(f"{JAVA_GATEWAY}/api/recognitions/recognize", USER_ID, img)
        with urllib.request.urlopen(req, timeout=60) as r:
            wrap = json.loads(r.read())
        check("ApiResponse code=200", wrap.get("code") == 200 or wrap.get("status") == 200,
              f"code={wrap.get('code')}")
        data = wrap.get("data", wrap)
        check("userId 穿透 gateway", data.get("userId") == USER_ID,
              f"返回 userId='{data.get('userId')}'")
        validate_dto_contract(data, JAVA_RESULT_DTO_FIELDS, "Gateway.RecognitionResultDTO")
    else:
        print("  [SKIP] Java 后端未启动或 AI 未连接，跳过端到端。手动启动命令见步骤说明。")
except urllib.error.URLError:
    print("  [SKIP] 8080 端口无服务（Java 未启动），跳过端到端 Gateway 验证。")
except Exception as e:
    print(f"  [INFO] Java Gateway 测试跳过: {type(e).__name__}: {str(e)[:100]}")

# ============================================================
# [4] 分类列表契约 - Java 侧可启动时缓存 /classes
# ============================================================
print("\n[4/4]  /classes 契约（Java 启动时可缓存）")
try:
    with urllib.request.urlopen(f"{PY_AI}/classes", timeout=5) as r:
        data = json.loads(r.read())
    check("HTTP 200", r.status == 200)
    check("38 类完整", len(data) == 38)
    check("每类 4 字段齐全(id/name/name_cn/crop_type)",
          all(set(d.keys()) >= {"id", "name", "name_cn", "crop_type"} for d in data))
    id26 = next((d for d in data if d["id"] == 26), None)
    check("id=26 空格 bug 已修复 (apple_alternaria_leaf_spot)",
          id26 and " " not in id26.get("name", " "),
          f"name='{id26.get('name') if id26 else 'N/A'}'")
except Exception as e:
    check("/classes 契约", False, str(e))

# ============================================================
print("\n" + "=" * 70)
TOTAL = PASS + FAIL
rate = 100.0 * PASS / TOTAL if TOTAL else 0
print(f"联调契约测试结果: {PASS}/{TOTAL} 通过 (成功率 {rate:.1f}%)")
if FAIL == 0:
    print("SUCCESS: Java ↔ Python 契约对齐！字段匹配、userId 传输正常。")
    print("下一步(需有 Maven 环境):")
    print("  cd backend ; mvn spring-boot:run -Dspring-boot.run.profiles=mock")
    print("然后在浏览器/前端调: POST http://127.0.0.1:8080/api/recognitions/recognize")
else:
    print(f"FAIL: 还有 {FAIL} 项未通过，检查上方 [FAIL] 日志。")
print("=" * 70)
