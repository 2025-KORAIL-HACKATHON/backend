# api/product_controller.py

from flask import Blueprint, request, jsonify
from services.product_service import search_products
import logging

logging.basicConfig(level=logging.INFO)

product_bp = Blueprint('product_api', __name__)

@product_bp.route('/search', methods=['POST'])
def search_products_endpoint():
    """상품 추천 요청을 처리하는 엔드포인트입니다."""
    

    request_data = request.get_json(silent=True) 
    
    # 데이터가 없거나 유효하지 않은 JSON일 경우 400 Bad Request 반환
    if not request_data:
        return jsonify({"error": "Invalid request format. JSON body required or failed to decode."}), 400
    
    # 2. 서비스 로직 실행 및 예외 처리
    try:
        result = search_products(request_data) 
        
        if isinstance(result, tuple):
            # 서비스 계층에서 명시적으로 반환한 오류 (예: 404, 400)
            error_data, status_code = result
            logging.warning(f"Client-side error during search: {error_data}")
            return jsonify(error_data), status_code
        else:
            # 정상적인 결과 반환 (200 OK)
            return jsonify(result)

    except Exception as e:
        # 서비스 함수 실행 중 발생한 예상치 못한 서버 내부 오류 (500)
        logging.error(f"Unexpected server error during product search: {e}", exc_info=True)
        return jsonify({"error": "Internal Server Error", "message": str(e)}), 500