# app.py (API 서버 최종 구조)

import os
from flask import Flask, request, jsonify
from sqlalchemy import create_engine
# 아래 db_config, seed_data는 DB 초기화를 위해 필요합니다.
from db_config import Base, SessionLocal 
from scripts.seed_data import init_db_and_seed_data
# 🌟 services/product_service.py의 실제 함수를 사용합니다. 🌟
from services.product_service import search_products 


# --- 1. DB 설정 및 Flask 앱 초기화 ---
DATABASE_URL = "sqlite:///./matching_db.sqlite"
engine = create_engine(DATABASE_URL)
app = Flask(__name__) # Flask 애플리케이션 생성


# --- 2. 시스템 초기화 함수 ---
def initialize_system():
    """DB 초기화 및 시드 데이터 삽입 (서버 시작 시 1회 실행)"""
    # 기존 DB 파일 삭제 및 재생성 로직 (개발 환경에서 유용)
    if os.path.exists("./matching_db.sqlite"):
        os.remove("./matching_db.sqlite")
        print("기존 DB 파일 삭제 완료.")
    
    print("--- 시스템 초기화 시작 ---")
    init_db_and_seed_data(engine)
    print("--- 시스템 초기화 완료 ---")

# --- 3. API 엔드포인트 정의 ---
@app.route('/api/recommend', methods=['POST'])
def recommend_products():
    """
    프론트엔드로부터 {user_id, region, duration_type}을 받아 추천 결과를 반환합니다.
    """
    # 3-1. 요청 데이터 확인
    if not request.is_json:
        return jsonify({"error": "유효하지 않은 요청입니다. JSON 형식이 필요합니다."}), 400
        
    request_data = request.get_json()
    
    # 필수 필드 체크 (user_id)
    if 'user_id' not in request_data:
        return jsonify({"error": "user_id가 요청에 포함되어야 합니다."}), 400
    
    print(f"✅ API 요청 수신: User ID {request_data['user_id']} ({request_data.get('region')})")

    # 3-2. 서비스 함수 호출 (실제 DB/LLM 로직 사용)
    result = search_products(request_data) 
    
    # 3-3. 응답 처리
    # services/product_service.py에서 (딕셔너리, 상태코드) 튜플을 반환할 수 있으므로 처리
    if isinstance(result, tuple):
        response_data, status_code = result
    else:
        response_data = result
        # 서비스 함수에서 에러 발생 시 (e.g., {"error": "..."}) 500 상태 코드 할당
        status_code = response_data.get('status_code', 200) 
        if "error" in response_data:
             status_code = response_data.get('status_code', 500)
             
    # API 응답 형식은 JSON으로 통일
    return jsonify(response_data), status_code

# --- 4. 메인 실행 블록 ---
if __name__ == "__main__":
    # 🌟 서버 시작 시 DB 초기화 🌟
    initialize_system()
    
    # 🌟 Flask 앱 실행 (CORS 설정을 추가하여 프론트엔드 접근을 허용해야 할 수 있습니다.) 🌟
    app.run(debug=True, port=5000)