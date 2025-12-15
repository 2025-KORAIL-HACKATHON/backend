# C:\korail_traction\services\product_service.py (search_products 함수 수정)

# ... (기존 import 문 및 함수들 유지) ...

# --- 메인 검색 함수 ---
def search_products(request_data):
    """통합 여행 추천: 상품 + 음식점 + 관광지"""
    
    user_id = request_data.get('user_id')
    region = request_data.get('region') 
    duration_type = request_data.get('duration_type') 

    if not user_id:
        # 튜플 반환 시 app.py의 튜플 처리 로직을 위해 첫 번째 요소에 딕셔너리를 넣음
        return {"error": "user_id는 필수입니다."}, 400

    db = SessionLocal()
    try:
        # 1. 사용자 프로필 조회 (DB 사용)
        user_profile_data = get_user_profile_data(db, user_id)
        
        if not user_profile_data:
            return {"error": "사용자 프로필을 찾을 수 없습니다."}, 404
        
        # UserProfile 모델 인스턴스를 직접 가져와서 is_package 필드를 확인합니다.
        # my_is_package 필드가 UserProfile 모델에 있다고 가정합니다.
        user_model = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        is_package_preference = user_model.my_is_package # 🌟 UserProfile 모델의 is_package 필드명 확인 필요 🌟
        
        # 프로필에서 값 추출 (요청값이 없으면 프로필값 사용)
        region = region or user_profile_data.get('region')
        duration_type = duration_type or user_profile_data.get('duration_type')
        
        if not region:
            return {"error": "여행 지역 정보가 없습니다."}, 400
        
        # duration_type을 days(일수)로 변환
        days = parse_days_from_duration(duration_type)
            
        # 2. 상품 데이터 로드 및 1차 필터링
        all_products = load_product_data()
        
        # ----------------------------------------------------
        # 🌟🌟🌟 핵심 분기 로직 🌟🌟🌟
        # ----------------------------------------------------
        
        if is_package_preference:
            # 📌 case 1: is_package가 True인 경우 (CSV 키워드 매칭만)
            
            # UserProfile 모델에서 선호 키워드를 직접 가져오거나, profile_data에서 추출합니다.
            preferred_keyword = user_profile_data.get("preference_keywords", "")
            
            if not preferred_keyword:
                return {"error": "패키지 추천을 위한 선호 키워드가 프로필에 없습니다."}, 400
                
            # CSV 데이터의 필드 이름을 확인하여 로직을 작성합니다.
            
            # CSV 컬럼 이름 매칭 (load_product_data에서 로드된 딕셔너리 리스트 사용)
            matched_products = [
                p for p in all_products 
                if preferred_keyword in p.get('keywords', '') and 
                   p.get('region', '').lower() == region.lower() and
                   matches_duration_type(p, duration_type)
            ]
            
            # 최종 응답 형식 맞추기
            final_products = [
                {
                    "productId": p.get('product_id'),
                    "productName": p.get('name'), # 상품명이 'name' 필드에 있다고 가정
                    "keywords": p.get('keywords', '')
                }
                for p in matched_products
            ]

            # LLM 일정 추천 없이, 상품 목록과 빈 일정만 반환
            final_response = {
                "matched_products": final_products,
                "daily_itinerary": []
            }
            
            return final_response
            
        else:
            # 📌 case 2: is_package가 False인 경우 (LLM 전체 추천)
            
            filtered_products = [
                p for p in all_products 
                if p.get('region', '').lower() == region.lower() 
                and matches_duration_type(p, duration_type)
            ]

            if not filtered_products:
                return {"matched_products": [], "daily_itinerary": []}

            # 3. AI 상품 추천
            ai_product_response = call_llm_for_product_matching(user_profile_data, filtered_products)
            product_result = json.loads(ai_product_response)
            
            matched_products = product_result.get("matched_products", [])
            
            # 4. 선택된 상품의 키워드 추출
            product_keywords = ", ".join([p.get('keywords', '') for p in matched_products])
            
            # 5. 관광 API에서 음식점 및 관광지 데이터 가져오기
            tourism_data = fetch_tourism_data_from_api(region)
            restaurants = tourism_data.get("restaurants", [])
            tourism_spots = tourism_data.get("tourism_spots", [])
            
            # 6. AI 일정 추천
            ai_itinerary_response = call_llm_for_daily_itinerary(
                user_profile_data, 
                product_keywords, 
                region, 
                restaurants,
                tourism_spots,
                days
            )
            itinerary_result = json.loads(ai_itinerary_response)
            
            # 7. 최종 응답 구성 (LLM이 반환한 상품명/ID/키워드를 사용)
            final_products = [
                {
                    "productId": item.get('product_id'),
                    "productName": item.get('product_name'), # LLM 응답 필드명에 맞춤
                    "keywords": item.get('keywords', '')
                }
                for item in matched_products
            ]
            
            final_response = {
                "matched_products": final_products,
                "daily_itinerary": itinerary_result.get("daily_itinerary", [])
            }
            
            return final_response
        
    except json.JSONDecodeError as e:
        print(f"❌ AI 응답 파싱 오류: {e}")
        return {"error": "AI 응답 파싱 실패"}, 500
        
    except Exception as e:
        print(f"❌ 서비스 오류: {e}")
        return {"error": "서비스 처리 중 오류", "message": str(e)}, 500

    finally:
        db.close()