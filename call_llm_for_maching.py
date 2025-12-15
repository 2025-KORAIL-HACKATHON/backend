# =======================================================
# LLM 기반 매칭 점수 계산 로직
# =======================================================

# 전제: User, CompanionProfile 모델이 정의되어 있고, 
# SEED_PROFILES_FINAL 더미 데이터가 DB에 삽입되어 있다고 가정합니다.

# 가상의 LLM 호출 함수 (실제 API 호출 코드로 대체해야 함)
def call_llm_for_matching_score(prompt):
    """
    LLM API를 호출하여 프롬프트를 전달하고, 
    응답에서 매칭 점수(0~100)를 추출합니다.
    """
    # 실제 구현 시, LLM 응답을 파싱하여 점수를 추출하는 로직 필요
    # 예시: LLM이 "Score: 85/100"을 반환하면 85를 추출
    
    import random
    # 임시로 랜덤 점수를 반환하며, 높은 점수가 나올 가능성이 높은 로직 (테스트용)
    return random.randint(70, 95) 

def generate_matching_prompt(current_user_data, candidate_data):
    """
    LLM에 전달할 매칭 프롬프트를 구성합니다.
    이 프롬프트가 매칭의 정확도를 결정하는 가장 중요한 요소입니다.
    """
    # 현재 사용자의 기본 정보
    current_user_info = f"""
    [나의 프로필]
    - MBTI: {current_user_data['profile'].my_mbti_type}
    - 기상 유형: {current_user_data['profile'].my_wake_up_type}
    - 음식 취향: {current_user_data['profile'].my_food_style}
    - 금연/금주: 금연={current_user_data['profile'].my_other_note}, 금주={current_user_data['profile'].my_other_note}
    """
    
    # 현재 사용자가 원하는 동행자 조건 (필터 + 자유 텍스트)
    current_prefs = f"""
    [내가 원하는 동행자 조건]
    - 연령: {current_user_data['profile'].preferred_age}
    - 성별: {current_user_data['profile'].preferred_gender}
    
    # 후보자의 프로필 (나의 희망 조건과 비교될 대상)
    candidate_profile = f"""
    [후보자의 프로필]
    - 나이: {candidate_data['user'].age}
    - 성별: {candidate_data['user'].my_gender}
    - MBTI: {candidate_data['profile'].my_mbti_type}
    - 기상 유형: {candidate_data['profile'].my_wakeup_type}
    - 음식 취향: {candidate_data['profile'].my_food_preference}
    - 금연/금주: 금연={candidate_data['profile'].my_other_note}, 금주={candidate_data['profile'].my_other_note}
    """
    
    prompt = f"""
    당신은 전문 매칭 엔진입니다. 아래 '나의 프로필'과 '내가 원하는 동행자 조건'을 바탕으로, 
    '후보자의 프로필'이 얼마나 적합한지 판단하여 0점에서 100점 사이의 점수로만 출력하세요.
    
    [핵심 판단 기준]
    1. **필터 일치**: 성별, 나이대, 지역 필터가 부합하는가? (불일치 시 0점 가까이 감점)
    2. **스타일 충돌**: '느긋하게' vs '빡빡하게', '아침형' vs '저녁형' 등 **여행의 핵심 스타일**이 충돌하는가? (충돌 시 중대 감점)
    3. **my_mbti와 preferred_mbti_type과 **: 후보자의 MBTI(ISTP)와 '빡빡한 일정'이 '계획적이고 활발한 동행'이라는 나의 선호 유형과 충돌하지 않는가?
    
    {current_user_info}
    {current_prefs}
    {candidate_profile}
    
    Score: [여기에 0-100점 사이의 점수만 출력]
    
    return prompt

def match_companions_llm(current_user_id):
    """
    LLM을 사용하여 동행자 후보를 매칭하고 점수를 반환합니다.
    """
    current_user_data = get_user_profile(current_user_id) # 가상의 DB 조회 함수
    candidate_profiles = get_all_other_profiles(current_user_id) # 가상의 DB 조회 함수
    
    match_results = []

    for candidate in candidate_profiles:
        
        # 1. LLM에게 전달할 프롬프트 생성
        prompt = generate_matching_prompt(current_user_data, candidate)
        
        # 2. LLM 호출 및 점수 획득
        match_score = call_llm_for_matching_score(prompt)
        
        match_results.append({
            'candidate_id': candidate['user'].id,
            'nickname': candidate['user'].nickname,
            'score': match_score
        })

    # 3. 점수가 높은 순서로 정렬
    match_results.sort(key=lambda x: x['score'], reverse=True)
    
    return match_results

# 사용 예시:
# matching_results = match_companions_llm(current_user_id=1)

print(f"--- LLM 매칭 프롬프트 (User 1 -> User 2) ---")
print(matching_prompt)
print(f"--------------------------------------------")
print(f"최종 매칭 점수 (LLM 시뮬레이션): {final_score}점")