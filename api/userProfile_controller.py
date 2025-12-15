from flask import request, jsonify
from datetime import datetime
# from database import db, UserProfile, User # 데이터베이스 모델 및 세션 객체를 임포트한다고 가정

def create_user_profile():
    # 1. 요청 데이터 유효성 검사 및 추출
    try:
        data = request.json
    except Exception:
        return jsonify({"message": "잘못된 요청 형식입니다. JSON 데이터를 보내주세요."}), 400

    # ❗ 필수 필드 정의 및 누락 검사
    required_fields = [
        'user_id', 'nick_name', 'gender', 'birth', 'residential_area', 
        'other_note', 'wakeup_type', 'preference_keywords', 'duration_type',
        'region', 'schedule_intensity', 'travel_personnel', 'accompaniment_type', 'mbti_type', 'food_preference'
    ]
    for field in required_fields:
        if field not in data:
            return jsonify({"message": f"필수 필드 '{field}'가 누락되었습니다. (Required: {', '.join(required_fields)})"}), 400
    
    # 2. 데이터 형식 변환 및 정제
    try:
        # 'birth'는 문자열로 들어오므로 Date 타입으로 변환 필요
        birth_date = datetime.strptime(data['birth'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({"message": "생년월일(birth) 형식이 올바르지 않습니다. YYYY-MM-DD 형식이어야 합니다."}), 400
        
    # 'travel_personnel'은 Integer 타입으로 변환 필요
    try:
        travel_personnel = int(data.get('travel_personnel', 1)) # 기본값 1
    except ValueError:
        return jsonify({"message": "여행 인원수(travel_personnel)는 정수여야 합니다."}), 400


    # 3. 서비스 계층 (DB 저장) 호출
    try:
        # 3-1. 새 프로필 객체 생성 (SQLAlchemy 모델 사용 예시)
        new_profile = UserProfile(
            user_id=data['user_id'],
            nick_name=data['nick_name'],
            gender=data['gender'],
            birth=birth_date,
            residential_area=data['residential_area'],
            other_note=data.get('other_note'),
            wakeup_type=data['wakeup_type'],
            preference_keywords=data.get('preference_keywords'),
            duration_type=data.get('duration_type'),
            region=data.get('region'),
            schedule_intensity=data.get('schedule_intensity'),
            travel_personnel=travel_personnel,
            accompaniment_type=data.get('accompaniment_type'),
            mbti_type=data['mbti_type'],
            food_preference=data.get('food_preference')
        )

        db.session.add(new_profile)
        db.session.commit()
        
        profile_id = new_profile.profile_id


        # 임시 응답 데이터 (실제로는 저장된 객체를 기반으로 구성)
        profile_id = 1001 
        
        # 4. 성공 응답 반환
        return jsonify({
            "message": "유저 프로필이 성공적으로 생성되었습니다.",
            "data": {
                "profile_id": profile_id,
                "user_id": data['user_id'],
                "nick_name": data['nick_name']
            }
        }), 201 # HTTP 201 Created

    except Exception as e:
        # db.session.rollback() # DB 오류 시 롤백
        print(f"프로필 생성 중 오류 발생: {e}")
        # user_id가 이미 존재하는 경우 (unique=True 제약 조건 위반) 등을 포함
        return jsonify({"message": "프로필 생성에 실패했습니다. (중복된 User ID이거나 DB 오류일 수 있습니다.)"}), 500


 @app.route('/api/v1/users/profile', methods=['POST'])
 def api_create_user_profile():
     return create_user_profile()

def update_user_profile(user_id):
    # 1. 요청 데이터 유효성 검사 및 추출
    try:
        data = request.json
    except Exception:
        return jsonify({"message": "잘못된 요청 형식입니다. JSON 데이터를 보내주세요."}), 400

    # 2. DB에서 기존 프로필 찾기
    """
    profile_to_update = db.session.query(UserProfile).filter_by(user_id=user_id).first()
    
    if not profile_to_update:
        return jsonify({"message": f"User ID {user_id}에 해당하는 프로필을 찾을 수 없습니다."}), 404 # 404 Not Found
    """
    # [임시] DB에서 찾았다고 가정 (실제 DB 연결 필요)
    profile_to_update = True 
    
    if not profile_to_update:
         return jsonify({"message": f"User ID {user_id}에 해당하는 프로필을 찾을 수 없습니다."}), 404

    # 3. 데이터 업데이트 및 형식 변환
    try:
        # 요청 데이터(data)를 반복하며 DB 객체(profile_to_update)의 필드를 업데이트
        for key, value in data.items():
            # 허용된 필드만 업데이트하도록 제한
            if hasattr(UserProfile, key):
                
                # 특정 필드는 데이터 타입 변환 필요 (예외 처리)
                if key == 'birth':
                    # 'birth'는 문자열로 들어오므로 Date 타입으로 변환
                    setattr(profile_to_update, key, datetime.strptime(value, '%Y-%m-%d').date())
                elif key == 'travel_personnel':
                    # 'travel_personnel'은 Integer 타입으로 변환
                    setattr(profile_to_update, key, int(value))
                else:
                    # 나머지 필드는 그대로 업데이트
                    setattr(profile_to_update, key, value)
            
            # 여기서 허용되지 않은 필드에 대한 경고/오류 처리 로직을 추가할 수 있습니다.
            # else:
            #    print(f"경고: 허용되지 않은 필드 {key}는 무시됩니다.")
        
        # 4. DB 커밋 (변경 사항 저장)
        # db.session.commit()
        
        # 5. 성공 응답 반환 (수정된 객체 또는 간단한 성공 메시지)
        return jsonify({
            "message": f"유저 프로필 (User ID: {user_id})이 성공적으로 수정되었습니다.",
            "data": {
                "user_id": user_id,
                "nick_name": data.get('nick_name', '기존 닉네임') # 수정된 값 반환
            }
        }), 200 # HTTP 200 OK

    except ValueError:
        # 날짜/정수 형식 변환 오류 발생 시
        # db.session.rollback() 
        return jsonify({"message": "입력 데이터 형식이 올바르지 않습니다. (예: birth나 travel_personnel 타입 오류)"}), 400
        
    except Exception as e:
        # db.session.rollback() 
        print(f"프로필 수정 중 오류 발생: {e}")
        return jsonify({"message": "서버 오류로 인해 프로필 수정에 실패했습니다."}), 500


 @app.route('/api/v1/users/profile/<int:user_id>', methods=['PATCH'])
 def api_update_user_profile(user_id):
     return update_user_profile(user_id)