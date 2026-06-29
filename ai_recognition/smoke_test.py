
import urllib.request
import urllib.error
import os
import json
import uuid
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_IMG = os.path.join(BASE_DIR, "models", "_test_img.jpg")
API = "http://127.0.0.1:8000"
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

print("=" * 70)
print("Phase 1 - 病虫害识别模块 全链路冒烟测试")
print("=" * 70)

# ==============================================================
# 1. 首页接口
# ==============================================================
print("\n[1/6] 首页 /")
try:
    with urllib.request.urlopen(f"{API}/", timeout=10) as r:
        data = json.loads(r.read())
    check("HTTP 200", r.status == 200)
    check("message 字段", "message" in data)
    check("mode 字段 = onnx", data.get("mode") == "onnx")
    check("schemaVersion 存在", "schemaVersion" in data)
except Exception as e:
    check("首页访问", False, str(e))

# ==============================================================
# 2. 健康检查
# ==============================================================
print("\n[2/6] 健康检查 /health")
try:
    with urllib.request.urlopen(f"{API}/health", timeout=10) as r:
        data = json.loads(r.read())
    check("HTTP 200", r.status == 200)
    check("status = healthy", data.get("status") == "healthy")
    check("model_loaded = True", data.get("model_loaded") == True)
    check("device = cpu", data.get("device") == "cpu")
    extra = data.get("extra", {})
    check("extra.mode = onnx", extra.get("mode") == "onnx")
    check("extra.model_version 存在", bool(extra.get("model_version")))
    check("extra.low_conf_threshold = 0.6", abs(float(extra.get("low_conf_threshold", 0)) - 0.6) < 0.01)
    check("extra.max_image_mb = 5", int(extra.get("max_image_mb", 0)) == 5)
except Exception as e:
    check("健康检查", False, str(e))

# ==============================================================
# 3. 分类列表
# ==============================================================
print("\n[3/6] 分类列表 /classes")
try:
    with urllib.request.urlopen(f"{API}/classes", timeout=10) as r:
        data = json.loads(r.read())
    check("HTTP 200", r.status == 200)
    check("38 类病害", len(data) == 38, f"(实际 {len(data)})")
    ids = [d.get("id") for d in data]
    check("id 0~37 完整", set(ids) == set(range(38)))
    check("字段齐全(id/name/name_cn/crop_type)",
          all(all(k in d for k in ("id", "name", "name_cn", "crop_type")) for d in data))
    # 检查已修复的空格bug
    d26 = next((d for d in data if d.get("id") == 26), None)
    check("id=26 无空格bug", d26 and " " not in d26.get("name", " "),
          f"name='{d26.get('name') if d26 else 'N/A'}'")
except Exception as e:
    check("分类列表", False, str(e))

# ==============================================================
# 4. 图片识别（multipart上传）
# ==============================================================
print("\n[4/6] 图片识别 /recognize")
try:
    with open(TEST_IMG, "rb") as f:
        img = f.read()
    boundary = "----Smoke" + uuid.uuid4().hex
    body = bytearray()
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(b'Content-Disposition: form-data; name="userId"\r\n\r\n')
    body.extend(b"smoke_test_user\r\n")
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(f'Content-Disposition: form-data; name="file"; filename="leaf.jpg"\r\n'.encode())
    body.extend(b"Content-Type: image/jpeg\r\n\r\n")
    body.extend(img)
    body.extend(b"\r\n")
    body.extend(f"--{boundary}--\r\n".encode())
    body = bytes(body)
    req = urllib.request.Request(
        f"{API}/recognize", data=body, method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    check("HTTP 200", r.status == 200)
    check("id 字段", bool(data.get("id")) and data["id"].startswith("rec_"))
    check("userId = smoke_test_user", data.get("userId") == "smoke_test_user")
    check("diseaseId 合法 (0~37 或 -1)",
          isinstance(data.get("diseaseId"), int) and (-1 <= data["diseaseId"] <= 37))
    check("diseaseName 字符串", bool(data.get("diseaseName")) and isinstance(data["diseaseName"], str))
    check("confidence ∈ [0,1]", 0.0 <= float(data.get("confidence", -1)) <= 1.0)
    check("dangerLevel 合法", data.get("dangerLevel") in ("low", "moderate", "high", "critical"))
    check("status = completed", data.get("status") == "completed")
    check("symptoms 是列表", isinstance(data.get("symptoms"), list))
    sug = data.get("suggestion", {})
    check("suggestion 字段完整",
          all(k in sug for k in ("suggestionId","diseaseName","preventionMethods",
                                 "chemicalControls","biologicalControls","precautions")))
    check("createdAt 存在", bool(data.get("createdAt")))
    check("schemaVersion = 1.0", data.get("schemaVersion") == "1.0")
except Exception as e:
    check("图片识别", False, str(e))

# ==============================================================
# 5. Base64 识别接口
# ==============================================================
print("\n[5/6] Base64 识别 /recognize/base64")
try:
    import base64
    with open(TEST_IMG, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    payload = json.dumps({"image": b64, "userId": "smoke_b64_user"}).encode()
    req = urllib.request.Request(
        f"{API}/recognize/base64", data=payload, method="POST",
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    check("HTTP 200", r.status == 200)
    check("userId 匹配", data.get("userId") == "smoke_b64_user")
    check("diseaseId 合法", isinstance(data.get("diseaseId"), int))
    check("confidence 存在", "confidence" in data)
except Exception as e:
    check("Base64 识别", False, str(e))

# ==============================================================
# 6. 防治建议
# ==============================================================
print("\n[6/6] 防治建议 /prevention/{name}")
try:
    with urllib.request.urlopen(f"{API}/prevention/tomato_early_blight", timeout=10) as r:
        data = json.loads(r.read())
    check("HTTP 200", r.status == 200)
    check("prevention_methods 列表", isinstance(data.get("prevention_methods"), list) and len(data["prevention_methods"]) > 0)
    check("source = local", data.get("source") == "local")
    check("precautions 字符串", isinstance(data.get("precautions"), str))
except Exception as e:
    check("防治建议", False, str(e))

# ==============================================================
# 总结
# ==============================================================
print("\n" + "=" * 70)
TOTAL = PASS + FAIL
rate = 100.0 * PASS / TOTAL if TOTAL else 0
print(f"测试结果: {PASS}/{TOTAL} 通过 (成功率 {rate:.1f}%)")
if FAIL == 0:
    print("✅ Phase 1 全链路冒烟验证 全部通过！")
else:
    print(f"❌ 有 {FAIL} 项失败，请检查上方 [FAIL] 日志")
print("=" * 70)
sys.exit(0 if FAIL == 0 else 1)
