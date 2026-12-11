import asyncio
from prisma import Prisma, Json


STATIONS = [
    ("SEL", "서울", "수도권", "경부선", 1),
    ("YSN", "용산", "수도권", "호남선", 2),
    ("CLR", "청량리", "수도권", "강릉선", 3),
    ("GMG", "광명", "수도권", "경부고속선", 4),
    ("SWN", "수원", "수도권", "경부선", 5),
    ("CAA", "천안아산", "충청권", "경부고속선", 6),
    ("OSG", "오송", "충청권", "경부고속선", 7),
    ("DJN", "대전", "충청권", "경부선", 8),
    ("DDG", "동대구", "경상권", "경부선", 9),
    ("SGJ", "신경주", "경상권", "경부고속선", 10),
    ("USN", "울산", "경상권", "경부고속선", 11),
    ("BSN", "부산", "경상권", "경부선", 12),
    ("PCG", "평창", "강원권", "강릉선", 13),
    ("GNG", "강릉", "강원권", "강릉선", 14),
    ("JJN", "전주", "전라권", "전라선", 15),
    ("YSU", "여수EXPO", "전라권", "전라선", 16),
    ("GJS", "광주송정", "전라권", "호남선", 17),
]

TRAIN_SCHEDULES = [
    # 대전 <-> 강릉
    ("sched_djn_gng_1", "KTX-이음", "KTX-이음 809", "대전", "강릉", "09:55", "11:58", 123, "2시간 3분", 27600, 14, "M 5% 적립", "원주", "평창", 0, "정시 운행"),
    ("sched_djn_gng_2", "KTX-이음", "KTX-이음 815", "대전", "강릉", "13:20", "15:25", 125, "2시간 5분", 27600, 22, "M 5% 적립", "대전", "오송", 0, "정시 운행"),
    ("sched_djn_gng_3", "ITX-새마을", "ITX-새마을 1051", "대전", "강릉", "15:10", "18:15", 185, "3시간 5분", 19800, 31, "특가 10%", "제천", "원주", 5, "5분 지연"),
    ("sched_gng_djn_1", "KTX-이음", "KTX-이음 814", "강릉", "대전", "17:10", "19:14", 124, "2시간 4분", 27600, 19, "M 5% 적립", "강릉", "진부", 0, "정시 운행"),
    ("sched_gng_djn_2", "KTX-이음", "KTX-이음 820", "강릉", "대전", "19:30", "21:33", 123, "2시간 3분", 27600, 27, None, "평창", "만종", 0, "정시 운행"),
    # 서울 <-> 강릉
    ("sched_sel_gng_1", "KTX-이음", "KTX-이음 803", "서울", "강릉", "08:01", "09:58", 117, "1시간 57분", 27600, 12, "M 5% 적립", "청량리", "양평", 0, "정시 운행"),
    ("sched_sel_gng_2", "KTX-이음", "KTX-이음 807", "서울", "강릉", "10:01", "11:57", 116, "1시간 56분", 27600, 9, "인기 열차", "만종", "횡성", 0, "정시 운행"),
    ("sched_sel_gng_3", "KTX-이음", "KTX-이음 813", "서울", "강릉", "14:01", "15:59", 118, "1시간 58분", 27600, 25, "M 5% 적립", "서울", "청량리", 0, "정시 운행"),
    ("sched_gng_sel_1", "KTX-이음", "KTX-이음 818", "강릉", "서울", "17:30", "19:28", 118, "1시간 58분", 27600, 16, "M 5% 적립", "강릉", "평창", 0, "정시 운행"),
    ("sched_gng_sel_2", "KTX-이음", "KTX-이음 824", "강릉", "서울", "20:00", "21:57", 117, "1시간 57분", 27600, 34, None, "평창", "청량리", 0, "정시 운행"),
    # 서울 <-> 부산
    ("sched_sel_bsn_1", "KTX", "KTX 015", "서울", "부산", "08:30", "11:08", 158, "2시간 38분", 59800, 18, "M 5% 적립", "대전", "동대구", 0, "정시 운행"),
    ("sched_sel_bsn_2", "KTX", "KTX 023", "서울", "부산", "10:28", "13:02", 154, "2시간 34분", 59800, 7, "최단 소요", "천안아산", "대전", 3, "3분 지연"),
    ("sched_sel_bsn_3", "ITX-새마을", "ITX-새마을 1005", "서울", "부산", "11:15", "16:10", 295, "4시간 55분", 42600, 40, "특가 15%", "수원", "평택", 0, "정시 운행"),
    ("sched_sel_bsn_4", "무궁화호", "무궁화호 1209", "서울", "부산", "12:05", "17:35", 330, "5시간 30분", 28600, 48, None, "영등포", "수원", 0, "정시 운행"),
    ("sched_bsn_sel_1", "KTX", "KTX 044", "부산", "서울", "17:20", "19:58", 158, "2시간 38분", 59800, 21, "M 5% 적립", "동대구", "대전", 0, "정시 운행"),
    ("sched_bsn_sel_2", "KTX", "KTX 052", "부산", "서울", "19:15", "21:50", 155, "2시간 35분", 59800, 29, None, "울산", "신경주", 0, "정시 운행"),
    # 서울 <-> 대전
    ("sched_sel_djn_1", "KTX", "KTX 019", "서울", "대전", "09:00", "10:02", 62, "1시간 2분", 23700, 33, "M 5% 적립", "광명", "천안아산", 0, "정시 운행"),
    ("sched_djn_sel_1", "KTX", "KTX 048", "대전", "서울", "18:10", "19:11", 61, "1시간 1분", 23700, 24, None, "오송", "천안아산", 0, "정시 운행"),
    # 용산 <-> 여수EXPO
    ("sched_ysn_ysu_1", "KTX", "KTX 507", "용산", "여수EXPO", "08:50", "11:48", 178, "2시간 58분", 47200, 15, "M 5% 적립", "익산", "전주", 0, "정시 운행"),
    ("sched_ysu_ysn_1", "KTX", "KTX 518", "여수EXPO", "용산", "17:45", "20:42", 177, "2시간 57분", 47200, 20, "M 5% 적립", "순천", "남원", 0, "정시 운행"),
    # 용산 <-> 전주
    ("sched_ysn_jjn_1", "KTX", "KTX 505", "용산", "전주", "08:20", "10:02", 102, "1시간 42분", 34400, 26, "M 5% 적립", "공주", "익산", 0, "정시 운행"),
    ("sched_jjn_ysn_1", "KTX", "KTX 520", "전주", "용산", "18:25", "20:06", 101, "1시간 41분", 34400, 19, None, "익산", "오송", 0, "정시 운행"),
]

PACKAGES = [
    {
        "id": "pkg_gangneung_food_1n2d",
        "title": "[KTX-이음 왕복] 강릉 중앙시장 먹방 & 안목 커피거리 1박2일",
        "region": "강원 강릉시",
        "period": "1박2일",
        "purposes": ["관광보다 먹방", "카페·디저트", "힐링·자연"],
        "price": 189000,
        "provider": "코레일관광개발",
        "description": "KTX-이음 왕복 승차권 + 오션뷰 호텔 1박 + 강릉 로컬 미식 바우처 포함",
        "highlights": ["KTX-이음 왕복 포함", "안목해변 오션뷰 숙박", "중앙시장 2만원 상품권"],
        "thumbnailUrl": "/images/packages/gangneung-food.jpg",
    },
    {
        "id": "pkg_gangneung_healing_day",
        "title": "[당일치기] 강릉 바다부채길 & 초당순두부 힐링 열차",
        "region": "강원 강릉시",
        "period": "당일",
        "purposes": ["힐링·자연", "관광보다 먹방"],
        "price": 98000,
        "provider": "코레일관광개발",
        "description": "당일 왕복 KTX + 전용 셔틀버스 + 정동진 해안단구 입장권",
        "highlights": ["당일 왕복 KTX", "전용 연계 셔틀", "초당순두부 정식 포함"],
        "thumbnailUrl": "/images/packages/gangneung-day.jpg",
    },
    {
        "id": "pkg_busan_ocean_1n2d",
        "title": "[KTX 왕복] 부산 해운대 블루라인파크 & 광안리 야경 1박2일",
        "region": "부산 해운대구",
        "period": "1박2일",
        "purposes": ["인생샷·포토", "관광보다 먹방", "도심·핫플"],
        "price": 239000,
        "provider": "레일투어",
        "description": "서울-부산 KTX 왕복 + 해운대 4성급 호텔 + 해변열차 자유이용권",
        "highlights": ["KTX 왕복 포함", "해변열차 탑승권", "해운대 4성급 조식 포함"],
        "thumbnailUrl": "/images/packages/busan-ocean.jpg",
    },
    {
        "id": "pkg_busan_food_2n3d",
        "title": "[KTX 자유여행] 부산 로컬 미식 2박3일 (자갈치·서면·전포)",
        "region": "부산 중구",
        "period": "2박3일",
        "purposes": ["관광보다 먹방", "도심·핫플"],
        "price": 315000,
        "provider": "코레일관광개발",
        "description": "미식가를 위한 부산 2박3일 자유일정 + 시티투어버스 2일권",
        "highlights": ["KTX 왕복", "부산역 도보 5분 호텔", "로컬 맛집 지도 & 할인쿠폰"],
        "thumbnailUrl": "/images/packages/busan-food.jpg",
    },
    {
        "id": "pkg_yeosu_night_1n2d",
        "title": "[KTX 왕복] 여수 밤바다 케이블카 & 게장 미식 1박2일",
        "region": "전남 여수시",
        "period": "1박2일",
        "purposes": ["관광보다 먹방", "힐링·자연", "인생샷·포토"],
        "price": 219000,
        "provider": "남도레일",
        "description": "용산-여수EXPO KTX 왕복 + 오션뷰 리조트 + 해상케이블카 크리스탈 캐빈",
        "highlights": ["크리스탈 캐빈 탑승권", "돌산 오션뷰 리조트", "봉산동 게장 백반"],
        "thumbnailUrl": "/images/packages/yeosu-night.jpg",
    },
    {
        "id": "pkg_jeonju_hanok_day",
        "title": "[당일] 전주 한옥마을 한복 체험 & 비빔밥 미식 투어",
        "region": "전북 전주시",
        "period": "당일",
        "purposes": ["역사·문화", "관광보다 먹방", "인생샷·포토"],
        "price": 89000,
        "provider": "코레일관광개발",
        "description": "KTX 왕복 + 한복 4시간 대여 + 전주 전통 비빔밥 식사권",
        "highlights": ["한복 대여 포함", "경기전 입장권", "남부시장 먹거리 쿠폰"],
        "thumbnailUrl": "/images/packages/jeonju-hanok.jpg",
    },
    {
        "id": "pkg_gyeongju_history_1n2d",
        "title": "[KTX 왕복] 경주 황리단길 & 동궁과 월지 야경 1박2일",
        "region": "경북 경주시",
        "period": "1박2일",
        "purposes": ["역사·문화", "인생샷·포토", "힐링·자연"],
        "price": 179000,
        "provider": "신라레일투어",
        "description": "신경주역 KTX 왕복 + 한옥 스테이 1박 + 야경 투어 가이드",
        "highlights": ["프리미엄 한옥 스테이", "황리단길 카페 쿠폰", "동궁과 월지 야경 해설"],
        "thumbnailUrl": "/images/packages/gyeongju-night.jpg",
    },
    {
        "id": "pkg_gangneung_2n3d",
        "title": "[KTX-이음] 강릉·속초 동해안 완전정복 2박3일",
        "region": "강원 강릉시",
        "period": "2박3일",
        "purposes": ["힐링·자연", "관광보다 먹방", "액티비티"],
        "price": 298000,
        "provider": "강원레일",
        "description": "강릉과 속초를 한 번에 즐기는 동해안 풀코스 자유패키지",
        "highlights": ["KTX-이음 왕복", "강릉·속초 2박 숙소", "아르떼뮤지엄 입장권"],
        "thumbnailUrl": "/images/packages/gangneung-2n3d.jpg",
    },
]

BENEFITS = [
    {
        "id": "ben_naeilro_pass",
        "title": "내일로 두번째 이야기 (연속 7일권)",
        "subtitle": "전국 KTX·일반열차 자유여행 패스",
        "category": "PASS",
        "discountText": "80,000원 (Youth 특가)",
        "requiresPurchaseHistory": False,
        "validUntil": "2026-12-31",
        "description": "KTX 좌석 지정 2회 + 일반열차(ITX-새마을·무궁화호) 자유석/입석 7일 무제한 이용",
    },
    {
        "id": "ben_ncard_commuter",
        "title": "코레일 N카드 (10회~30회 정기권)",
        "subtitle": "자주 이용하는 구간 최대 40% 상시 할인",
        "category": "PASS",
        "discountText": "최대 40% 할인",
        "requiresPurchaseHistory": False,
        "validUntil": "2026-12-31",
        "description": "동일 구간 KTX·새마을호 다회권 구매 시 횟수에 따라 15~40% 할인 혜택 제공",
    },
    {
        "id": "ben_ticket_holder_vip",
        "title": "승차권 구매 고객 전용 패키지 15,000원 할인",
        "subtitle": "코레일톡 열차 예매 이력 보유 고객 한정",
        "category": "COUPON",
        "discountText": "15,000원 즉시 할인",
        "requiresPurchaseHistory": True,
        "validUntil": "2026-12-31",
        "description": "승차권 구매 이력이 있는 회원에게 ko-trip 여행 패키지 예약 시 15,000원 할인 쿠폰 발급",
    },
    {
        "id": "ben_gangneung_coffee",
        "title": "강릉선 KTX-이음 제휴 카페 20% 할인권",
        "subtitle": "안목해변 커피거리 12개 제휴 매장",
        "category": "DISCOUNT",
        "discountText": "음료 20% 할인",
        "requiresPurchaseHistory": False,
        "validUntil": "2026-12-31",
        "description": "강릉역 도착 당일 모바일 쿠폰 제시 시 제휴 로스터리 카페 전 메뉴 20% 할인",
    },
    {
        "id": "ben_parking_30",
        "title": "역사 주차장 30% 할인 패스",
        "subtitle": "전국 코레일네트웍스 직영 주차장",
        "category": "DISCOUNT",
        "discountText": "주차요금 30% 할인",
        "requiresPurchaseHistory": True,
        "validUntil": "2026-12-31",
        "description": "열차 승차권 보유 고객 대상 역사 주차장 자동 정산 30% 할인 적용",
    },
]


async def seed() -> None:
    db = Prisma()
    await db.connect()

    try:
        print("1. Seeding users & travel profiles...")
        users_data = [
            ("user_demo_001", "demo@korail-talk.kr", "김코레일", True),
            ("user_mate_002", "jieun@korail-talk.kr", "이지은", True),
            ("user_mate_003", "minsu@korail-talk.kr", "박민수", True),
            ("user_mate_004", "seoyeon@korail-talk.kr", "최서연", True),
        ]
        for uid, email, name, verified in users_data:
            await db.user.upsert(
                where={"id": uid},
                data={
                    "create": {"id": uid, "email": email, "name": name, "isVerified": verified},
                    "update": {"name": name, "isVerified": verified},
                },
            )

        profiles_data = [
            (
                "user_demo_001", "김코레일", "기차러버", "M", "1997-05-14", "서울",
                "기차 창밖 풍경과 로컬 맛집 탐방을 좋아해요!", "ENFP", "morning",
                ["한식", "양식"], ["금연", "사진좋아함"], "K",
            ),
            (
                "user_mate_002", "이지은", "강릉바다", "F", "1998-08-21", "서울",
                "주말마다 KTX 타고 바다 보러 떠나는 계획형 여행러입니다.", "ENFJ", "morning",
                ["한식", "카페·디저트"], ["금연", "사진좋아함"], "J",
            ),
            (
                "user_mate_003", "박민수", "부산먹방러", "M", "1995-11-03", "대전",
                "관광보다 로컬 맛집 줄서기 좋아하는 여유파입니다.", "ISFP", "flex",
                ["한식", "일식"], ["금연", "가볍게한잔"], "M",
            ),
            (
                "user_mate_004", "최서연", "여수밤바다", "F", "1999-02-19", "인천",
                "감성 카페랑 야경 산책 좋아하는 야행성 여행자예요.", "INFP", "night",
                ["양식", "카페·디저트"], ["금주", "금연"], "S",
            ),
        ]
        for uid, name, nick, gender, birth, region, intro, mbti, wake, food, etc, seed_ch in profiles_data:
            payload = {
                "name": name,
                "nickname": nick,
                "gender": gender,
                "birth": birth,
                "region": region,
                "intro": intro,
                "mbti": mbti,
                "wakeUp": wake,
                "food": food,
                "etc": etc,
                "avatarSeed": seed_ch,
            }
            await db.travelprofile.upsert(
                where={"userId": uid},
                data={"create": {"userId": uid, **payload}, "update": payload},
            )

        print("2. Seeding stations & station services...")
        station_id_map: dict[str, str] = {}
        for code, name, region, line_name, order in STATIONS:
            st = await db.station.upsert(
                where={"code": code},
                data={
                    "create": {
                        "code": code,
                        "name": name,
                        "region": region,
                        "lineName": line_name,
                        "isMajor": True,
                        "displayOrder": order,
                    },
                    "update": {
                        "name": name,
                        "region": region,
                        "lineName": line_name,
                        "displayOrder": order,
                    },
                },
            )
            station_id_map[name] = st.id

        # Detailed station guides, parking, airport buses for major stations
        service_seed = {
            "서울": {
                "platforms": [
                    {"platformNo": "3~6번 승강장", "direction": "하행 (대전·동대구·부산 방면)", "lines": ["경부고속선", "경부선"], "elevatorLocation": "2층 맞이방 중앙 4번 게이트 옆"},
                    {"platformNo": "7~10번 승강장", "direction": "하행 (강릉·동해 방면)", "lines": ["강릉선 KTX-이음"], "elevatorLocation": "2층 동쪽 통로 8번 게이트 인근"},
                ],
                "lockers": [
                    {"location": "2층 대합실 롯데마트 연결 통로", "sizes": ["소형", "중형", "대형", "특대형"], "feeText": "소형 2,000원 / 중형 3,000원 / 대형 4,000원 (2시간)", "operatingHours": "05:00 ~ 24:00"},
                    {"location": "1층 서부역 출구 방면", "sizes": ["소형", "중형", "대형"], "feeText": "소형 2,000원 / 중형 3,000원 (2시간)", "operatingHours": "05:00 ~ 24:00"},
                ],
                "facilities": [
                    {"name": "코레일 멤버십 라운지", "category": "라운지", "floor": "3층 대합실", "hours": "07:00 ~ 22:00"},
                    {"name": "스토리웨이 편의점", "category": "편의점", "floor": "2층 맞이방", "hours": "05:00 ~ 24:00"},
                    {"name": "공항철도 직통열차 환승통로", "category": "환승", "floor": "지하 2층", "hours": "05:20 ~ 23:40"},
                ],
                "parking": ("서울역 롯데마트 옥상/지하 주차장", 680, 142, "최초 30분 2,000원 / 추가 10분당 700원", 25000, 30, "코레일톡 당일 승차권 QR 인증 시 30% 할인"),
                "buses": [
                    ("6001", "인천국제공항 T1/T2", "서울역 버스환승센터 3번 승강장", "15~20분", "04:30", "20:50", 17000, "약 65분"),
                    ("6015", "인천국제공항 T1/T2", "서울역 서부 15번 출구 앞", "20~25분", "04:40", "20:30", 17000, "약 70분"),
                ],
            },
            "대전": {
                "platforms": [
                    {"platformNo": "1~4번 승강장", "direction": "상행 (서울·용산·강릉 방면)", "lines": ["경부고속선", "충북선"], "elevatorLocation": "3층 선상 맞이방 중앙"},
                    {"platformNo": "5~8번 승강장", "direction": "하행 (동대구·부산 방면)", "lines": ["경부고속선", "경부선"], "elevatorLocation": "3층 선상 맞이방 서광장 쪽"},
                ],
                "lockers": [
                    {"location": "3층 대합실 성심당 대전역점 인근", "sizes": ["소형", "중형", "대형"], "feeText": "소형 2,000원 / 중형 3,000원 / 대형 4,000원", "operatingHours": "05:00 ~ 24:00"},
                ],
                "facilities": [
                    {"name": "성심당 대전역점", "category": "베이커리", "floor": "2층 맞이방", "hours": "07:00 ~ 22:30"},
                    {"name": "대전역 여행센터", "category": "안내소", "floor": "3층 중앙", "hours": "09:00 ~ 18:00"},
                ],
                "parking": ("대전역 동광장 코레일 주차장", 420, 118, "최초 30분 1,500원 / 추가 10분당 500원", 15000, 30, "승차권 보유 고객 30% 할인 (1일 최대 10,500원)"),
                "buses": [
                    ("대전공항리무진", "인천국제공항 T1/T2", "대전역 동광장 공항버스 승강장", "30~40분", "04:00", "18:30", 26800, "약 2시간 40분"),
                ],
            },
            "강릉": {
                "platforms": [
                    {"platformNo": "1~2번 승강장", "direction": "상행 (평창·청량리·서울·대전 방면)", "lines": ["강릉선 KTX-이음"], "elevatorLocation": "1층 맞이방 중앙 게이트 좌측"},
                ],
                "lockers": [
                    {"location": "1층 대합실 관광안내소 옆", "sizes": ["소형", "중형", "대형", "캐리어 전용"], "feeText": "소형 2,000원 / 대형 4,000원 (4시간 기준)", "operatingHours": "05:30 ~ 23:30"},
                ],
                "facilities": [
                    {"name": "강릉시 관광안내센터", "category": "안내소", "floor": "1층 2번 출구 앞", "hours": "09:00 ~ 18:00"},
                    {"name": "강릉역 짐배송 서비스(짐캐리)", "category": "수하물", "floor": "1층 동쪽", "hours": "09:00 ~ 20:00"},
                ],
                "parking": ("강릉역 코레일네트웍스 주차장", 310, 94, "최초 30분 1,000원 / 추가 10분당 300원", 10000, 30, "당일 열차 승차권 제시 시 30% 할인"),
                "buses": [
                    ("강릉공항버스", "양양국제공항 / 인천국제공항", "강릉역 광장 시외버스 정류장", "60분", "05:30", "17:30", 29500, "약 3시간 10분"),
                ],
            },
            "부산": {
                "platforms": [
                    {"platformNo": "1~6번 승강장", "direction": "상행 (동대구·대전·서울 방면)", "lines": ["경부고속선", "경부선"], "elevatorLocation": "2층 맞이방 중앙 에스컬레이터 옆"},
                ],
                "lockers": [
                    {"location": "1층 광장 출구 인근 및 2층 대합실", "sizes": ["소형", "중형", "대형"], "feeText": "소형 2,000원 / 중형 3,000원 / 대형 4,000원", "operatingHours": "05:00 ~ 24:00"},
                ],
                "facilities": [
                    {"name": "부산역 유라시아플랫폼", "category": "문화공간", "floor": "광장 1~2층", "hours": "09:00 ~ 21:00"},
                    {"name": "삼진어묵 부산역점", "category": "특산품", "floor": "2층 맞이방", "hours": "07:30 ~ 22:00"},
                ],
                "parking": ("부산역 선상 주차장", 520, 165, "최초 30분 1,500원 / 추가 10분당 500원", 18000, 30, "코레일톡 승차권 QR 인증 시 30% 할인"),
                "buses": [
                    ("리무진 1", "김해국제공항", "부산역 광장 공항리무진 승강장", "30분", "05:20", "21:00", 7500, "약 45분"),
                ],
            },
        }

        for st_name, info in service_seed.items():
            sid = station_id_map[st_name]
            await db.stationguide.upsert(
                where={"stationId": sid},
                data={
                    "create": {
                        "stationId": sid,
                        "platforms": Json(info["platforms"]),
                        "lockers": Json(info["lockers"]),
                        "facilities": Json(info["facilities"]),
                        "notice": f"{st_name}역 승강장은 출발 15분 전부터 입장 가능합니다.",
                    },
                    "update": {
                        "platforms": Json(info["platforms"]),
                        "lockers": Json(info["lockers"]),
                        "facilities": Json(info["facilities"]),
                    },
                },
            )
            lot_name, total, avail, base_fee, daily_max, disc_rate, disc_note = info["parking"]
            await db.stationparking.upsert(
                where={"stationId": sid},
                data={
                    "create": {
                        "stationId": sid,
                        "lotName": lot_name,
                        "totalSpaces": total,
                        "availableSpaces": avail,
                        "baseFeeText": base_fee,
                        "dailyMaxFee": daily_max,
                        "ticketDiscountRate": disc_rate,
                        "ticketDiscountNote": disc_note,
                    },
                    "update": {
                        "availableSpaces": avail,
                        "ticketDiscountNote": disc_note,
                    },
                },
            )
            await db.airportbusroute.delete_many(where={"stationId": sid})
            for route_no, airport, point, interval, first_t, last_t, fare, dur in info["buses"]:
                await db.airportbusroute.create(
                    data={
                        "stationId": sid,
                        "routeNo": route_no,
                        "airportName": airport,
                        "boardingPoint": point,
                        "intervalMin": interval,
                        "firstBusTime": first_t,
                        "lastBusTime": last_t,
                        "fare": fare,
                        "durationText": dur,
                    }
                )

        print("3. Seeding train schedules...")
        for (
            sid, t_type, t_no, frm, to, dep, arr, dur_min, dur_txt,
            price, seats, badge, cur_st, nxt_st, delay, status_txt
        ) in TRAIN_SCHEDULES:
            payload = {
                "trainType": t_type,
                "trainNo": t_no,
                "fromStation": frm,
                "toStation": to,
                "departTime": dep,
                "arriveTime": arr,
                "durationMin": dur_min,
                "durationText": dur_txt,
                "price": price,
                "seatsLeft": seats,
                "badge": badge,
                "currentStation": cur_st,
                "nextStation": nxt_st,
                "delayMinutes": delay,
                "statusText": status_txt,
            }
            await db.trainschedule.upsert(
                where={"id": sid},
                data={"create": {"id": sid, **payload}, "update": payload},
            )

        print("4. Seeding travel packages...")
        for pkg in PACKAGES:
            pkg_id = pkg["id"]
            payload = {k: v for k, v in pkg.items() if k != "id"}
            await db.travelpackage.upsert(
                where={"id": pkg_id},
                data={"create": {"id": pkg_id, **payload}, "update": payload},
            )

        print("5. Seeding benefits...")
        for ben in BENEFITS:
            ben_id = ben["id"]
            payload = {k: v for k, v in ben.items() if k != "id"}
            await db.benefit.upsert(
                where={"id": ben_id},
                data={"create": {"id": ben_id, **payload}, "update": payload},
            )

        print("6. Seeding sample ko-mate posts & chat room...")
        mate_posts = [
            {
                "id": "post_gangneung_001",
                "authorId": "user_mate_002",
                "title": "[강릉 1박2일] KTX-이음 타고 안목 커피거리 & 중앙시장 먹방 가실 분!",
                "desc": "서울역에서 오전 8시 KTX-이음 타고 강릉 다녀올 메이트 구해요! 초당순두부, 닭강정, 오션뷰 카페 위주로 여유롭게 다닐 예정입니다.",
                "nickname": "강릉바다",
                "ageGroup": "20대 후반",
                "gender": "F",
                "start": "2026-12-19",
                "end": "2026-12-20",
                "daysText": "1박 2일",
                "region": "강원 강릉시",
                "period": "1박2일",
                "people": "2명",
                "intensity": "여유",
                "budget": "20만원대",
                "purpose": "관광보다 먹방",
                "mateTypes": ["사진 찍는 걸 좋아해요", "계획형(J)"],
                "companionSummary": "20~30대 · 비흡연 · 여유로운 먹방 일정 선호",
                "authorTags": ["ENFJ", "아침형", "한식", "금연"],
                "purposeImages": ["/images/mate/gangneung-coffee.jpg"],
            },
            {
                "id": "post_busan_002",
                "authorId": "user_mate_003",
                "title": "[부산 2박3일] 해운대 해변열차 + 자갈치 로컬 맛집 투어 메이트 모집",
                "desc": "대전역에서 KTX 타고 부산 갑니다! 돼지국밥, 밀면, 광안리 야경 같이 즐기실 편한 동행분 찾고 있어요.",
                "nickname": "부산먹방러",
                "ageGroup": "30대 초반",
                "gender": "ANY",
                "start": "2026-12-25",
                "end": "2026-12-27",
                "daysText": "2박 3일",
                "region": "부산 해운대구",
                "period": "2박3일",
                "people": "3~4명",
                "intensity": "중간",
                "budget": "30만원대",
                "purpose": "관광보다 먹방",
                "mateTypes": ["맛집 탐방 필수", "즉흥형(P)"],
                "companionSummary": "20~30대 · 성별 무관 · 가볍게 한잔 환영",
                "authorTags": ["ISFP", "유연형", "한식", "금연"],
                "purposeImages": ["/images/mate/busan-train.jpg"],
            },
            {
                "id": "post_yeosu_003",
                "authorId": "user_mate_004",
                "title": "[여수 1박2일] 여수 밤바다 케이블카 & 감성 카페 투어 동행 구해요",
                "desc": "용산역 KTX 출발! 오동도 산책하고 저녁에 낭만포차랑 해상케이블카 야경 볼 예정이에요. 사진 서로 예쁘게 찍어줄 분 환영합니다.",
                "nickname": "여수밤바다",
                "ageGroup": "20대 중반",
                "gender": "F",
                "start": "2026-12-26",
                "end": "2026-12-27",
                "daysText": "1박 2일",
                "region": "전남 여수시",
                "period": "1박2일",
                "people": "2명",
                "intensity": "여유",
                "budget": "20만원대",
                "purpose": "인생샷·포토",
                "mateTypes": ["사진 찍는 걸 좋아해요", "감성 카페 투어"],
                "companionSummary": "20대 여성 · 금연/금주 · 느긋한 일정",
                "authorTags": ["INFP", "저녁형", "양식", "금주"],
                "purposeImages": ["/images/mate/yeosu-night.jpg"],
            },
        ]
        for mp in mate_posts:
            pid = mp["id"]
            payload = {k: v for k, v in mp.items() if k != "id"}
            await db.matepost.upsert(
                where={"id": pid},
                data={"create": {"id": pid, **payload}, "update": payload},
            )

        # Sample chat room between user_mate_002 and user_demo_001
        room = await db.chatroom.upsert(
            where={"id": "room_demo_001"},
            data={
                "create": {
                    "id": "room_demo_001",
                    "postId": "post_gangneung_001",
                    "userAId": "user_mate_002",
                    "userBId": "user_demo_001",
                    "lastText": "안녕하세요! 강릉 KTX-이음 803호 같이 타면 좋을 것 같아요 :)",
                },
                "update": {},
            },
        )
        existing_msgs = await db.chatmessage.count(where={"roomId": room.id})
        if existing_msgs == 0:
            await db.chatmessage.create_many(
                data=[
                    {
                        "roomId": room.id,
                        "senderId": None,
                        "isSystem": True,
                        "text": "'[강릉 1박2일] KTX-이음 타고 안목 커피거리 & 중앙시장 먹방 가실 분!' 모집글에서 매칭이 완료되었습니다.",
                    },
                    {
                        "roomId": room.id,
                        "senderId": "user_mate_002",
                        "isSystem": False,
                        "text": "안녕하세요! 프로필 보니 아침형에 한식 좋아하시네요. 일정 잘 맞을 것 같아요!",
                    },
                    {
                        "roomId": room.id,
                        "senderId": "user_demo_001",
                        "isSystem": False,
                        "text": "안녕하세요! 강릉 KTX-이음 803호 같이 타면 좋을 것 같아요 :)",
                    },
                ]
            )

        print("Seed completed successfully!")
    finally:
        await db.disconnect()


if __name__ == "__main__":
    asyncio.run(seed())
