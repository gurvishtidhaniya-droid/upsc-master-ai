import urllib.request
import urllib.parse
import json
import random
import sys

BASE_URL = "http://127.0.0.1:8000"

def make_request(path, method="GET", data=None, token=None, is_form=False, headers_dict=None):
    url = f"{BASE_URL}{path}"
    headers = {}
    
    if headers_dict:
        headers.update(headers_dict)
        
    if data:
        if is_form:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            payload = urllib.parse.urlencode(data).encode("utf-8")
        else:
            headers["Content-Type"] = "application/json"
            payload = json.dumps(data).encode("utf-8")
    else:
        payload = None

    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, data=payload, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as res:
            res_data = res.read().decode("utf-8")
            return res.status, json.loads(res_data)
    except urllib.error.HTTPError as e:
        err_data = e.read().decode("utf-8")
        try:
            err_json = json.loads(err_data)
            return e.code, err_json
        except Exception:
            return e.code, {"detail": err_data}
    except Exception as e:
        return 500, {"detail": str(e)}

def test_endpoints():
    print("=== STARTING ENDPOINT TEST SUITE ===")
    
    # 1. Health check
    status, data = make_request("/")
    print(f"[Health Check] Status: {status}, Response: {data}")
    assert status == 200, "Health check failed"
    assert data["status"] == "online", "Platform is not online"

    # 2. Docs check
    # Try getting /docs
    req = urllib.request.Request(f"{BASE_URL}/docs")
    try:
        with urllib.request.urlopen(req) as res:
            print(f"[Docs Check] Status: {res.status}")
            assert res.status == 200, "Docs check failed"
    except Exception as e:
        print(f"[Docs Check] Failed: {e}")
        sys.exit(1)

    # 3. Registration
    random_id = random.randint(1000, 9999)
    email = f"officer_{random_id}@upsc.gov.in"
    password = "SecurePassword123!"
    reg_payload = {
        "email": email,
        "password": password,
        "full_name": f"Officer Trainee {random_id}",
        "role": "admin"  # Request admin to test admin-only endpoints
    }
    # Pass X-Setup-Key to allow admin registration
    headers_dict = {"X-Setup-Key": "SUPER_SECRET_UPSC_MASTER_TOKEN_OS_KEY_2026"}
    status, data = make_request("/api/v1/auth/register", method="POST", data=reg_payload, headers_dict=headers_dict)
    print(f"[Registration] Status: {status}, Response: {data}")
    assert status == 200, "Registration failed"
    assert data["status"] == "success", "Registration status was not success"

    # 4. Token / Login
    login_payload = {
        "username": email,
        "password": password
    }
    status, data = make_request("/api/v1/auth/token", method="POST", data=login_payload, is_form=True)
    print(f"[Token Login] Status: {status}, Response: {data}")
    assert status == 200, "Login failed"
    assert "access_token" in data, "Token missing in login response"
    token = data["access_token"]

    # 5. RAG Sources Check (Protected GET)
    status, data = make_request("/api/v1/rag/sources", token=token)
    print(f"[RAG Sources] Status: {status}, Count: {data.get('count', 0)}")
    assert status == 200, "RAG sources retrieval failed"

    # 6. RAG Query Check (Protected POST)
    query_payload = {
        "question": "What is the basic structure of the Constitution?"
    }
    status, data = make_request("/api/v1/rag/query", method="POST", data=query_payload, token=token)
    print(f"[RAG Query] Status: {status}, Success: {data.get('status')}")
    assert status == 200, "RAG query failed"

    # 7. Ingestion - Ingest File (Admin Only)
    # Using a fake/test markdown file in workspace root
    ingest_payload = {
        "file_path": "d:/upsc master project/README.md"
    }
    status, data = make_request("/api/v1/rag/ingest", method="POST", data=ingest_payload, token=token)
    print(f"[Ingest File] Status: {status}, Response: {data}")
    assert status == 200, "Document ingestion failed"

    # 8. Generation - Mains Answer Writer (Protected POST)
    mains_payload = {
        "question": "Analyze the impact of the 73rd Constitutional Amendment Act on rural self-governance in India.",
        "exam": "UPSC CSE"
    }
    status, data = make_request("/api/v1/generate/mains", method="POST", data=mains_payload, token=token)
    print(f"[Mains Gen] Status: {status}, Length of answer: {len(data.get('answer', ''))}")
    assert status == 200, "Mains generation failed"

    # 9. Generation - MCQ Generator (Protected POST)
    mcq_payload = {
        "topic": "Preamble to the Constitution",
        "exam": "UPSC CSE",
        "count": 3
    }
    status, data = make_request("/api/v1/generate/mcq", method="POST", data=mcq_payload, token=token)
    print(f"[MCQ Gen] Status: {status}, Response Length: {len(data.get('mcqs', ''))}")
    assert status == 200, "MCQ generation failed"

    # 10. Generation - Book Chapter (Admin Only)
    book_payload = {
        "chapter_title": "Emergency Provisions in India",
        "exam": "UPSC GS-II"
    }
    status, data = make_request("/api/v1/generate/book", method="POST", data=book_payload, token=token)
    print(f"[Book Gen] Status: {status}, Response Status: {data.get('status')}")
    assert status == 200, "Book chapter generation failed"

    # 11. Generation - Translator (Protected POST)
    translate_payload = {
        "text": "The Constitution of India is the supreme law of India.",
        "target_lang": "Hindi"
    }
    status, data = make_request("/api/v1/generate/translate", method="POST", data=translate_payload, token=token)
    print(f"[Translate] Status: {status}, Output: {data.get('translated_text')}")
    assert status == 200, "Translation failed"

    print("=== ALL ENDPOINTS PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    test_endpoints()
