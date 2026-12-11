# 코레일톡 여행상품·패스 백엔드 API 명세표 & cURL 예시

- **Base URL**: `http://localhost:8000/api/v1`
- **Swagger UI**: `http://localhost:8000/docs`
- **공통 성공 응답**: `{ "success": true, "data": ..., "message": null }`
- **공통 에러 응답**: `{ "success": false, "errorCode": "...", "message": "..." }`
- **인증 헤더 (둘 중 하나 사용)**:
  1. JWT: `Authorization: Bearer <accessToken>` (`/api/v1/auth/dev-login`으로 발급)
  2. 개발/테스트 헤더: `X-Test-User-Id: user_demo_001`

---

## 1. 전체 API 엔드포인트 명세표

| 도메인 | Method | Endpoint | 인증 | 설명 |
| :--- | :--- | :--- | :---: | :--- |
| **Auth** | `POST` | `/api/v1/auth/dev-login` | X | 개발/테스트용 JWT 토큰 발급 |
| **A. 예매** | `GET` | `/api/v1/stations` | X | 전국 주요 기차역 목록 조회 |
| **A. 예매** | `GET` | `/api/v1/trains/schedules` | X | 열차 시간표·운임·잔여석 조회 |
| **A. 예매** | `POST` | `/api/v1/tickets/quick-buy` | O | 가장 빠른 열차 간편구매 (편도/왕복) |
| **B. 부가** | `GET` | `/api/v1/services/station-guide?station=` | X | 역사 길안내 (승강장·보관함·편의시설) |
| **B. 부가** | `GET` | `/api/v1/services/train-location?from=&to=` | X | 실시간 열차 운행 위치 및 정시/지연 여부 |
| **B. 부가** | `GET` | `/api/v1/services/parking?station=` | X | 역사 주차장 잔여면 및 승차권 할인 안내 |
| **B. 부가** | `GET` | `/api/v1/services/airport-bus?station=` | X | 공항버스 연계 노선·배차·요금 안내 |
| **C. 프로필** | `GET` | `/api/v1/profile/me` | O | 내 여행 프로필 조회 (없으면 `null`) |
| **C. 프로필** | `PUT` | `/api/v1/profile/me` | O | 내 여행 프로필 생성/수정 |
| **C. 인증** | `GET` | `/api/v1/auth/verify` | O | 본인인증 상태 조회 |
| **C. 인증** | `POST` | `/api/v1/auth/verify` | O | 본인인증 완료 처리 |
| **D. ko-trip** | `POST` | `/api/v1/recommend/itinerary` | X | AI 자유여행 일정표 + 가는/오는 승차권 생성 |
| **D. ko-trip** | `POST` | `/api/v1/recommend/packages` | X | 도착지·기간·목적 기반 패키지 추천 (정렬/페이지네이션) |
| **E. 티켓** | `GET` | `/api/v1/tickets` | O | 내 예매 티켓/패키지 목록 조회 |
| **E. 티켓** | `POST` | `/api/v1/tickets` | O | 승차권(편도/왕복) 또는 패키지 예약 생성 |
| **E. 티켓** | `DELETE` | `/api/v1/tickets/{ticketId}` | O | 예매 취소 |
| **E. 티켓** | `GET` | `/api/v1/tickets/purchase-history` | O | 승차권 구매 이력 보유 여부 조회 |
| **E. 혜택** | `GET` | `/api/v1/benefits` | O | 혜택·정기권 목록 조회 |
| **E. 혜택** | `POST` | `/api/v1/benefits/{benefitId}/claim` | O | 혜택·정기권 발급 |
| **F. ko-mate** | `GET` | `/api/v1/mate/posts` | X | 메이트 모집글 목록 조회 및 필터링 |
| **F. ko-mate** | `GET` | `/api/v1/mate/posts/{postId}` | 선택 | 모집글 상세 조회 (로그인 시 매칭 점수 포함) |
| **F. ko-mate** | `POST` | `/api/v1/mate/posts/ai-draft` | X | Step1+Step2 기반 AI 모집글 초안 생성 |
| **F. ko-mate** | `POST` | `/api/v1/mate/posts` | O | 모집글 등록 |
| **F. ko-mate** | `POST` | `/api/v1/mate/posts/{postId}/match` | O | 매칭 신청 및 1:1 채팅방 자동 생성 (`roomId` 반환) |
| **G. 채팅** | `GET` | `/api/v1/chat/rooms` | O | 내 채팅방 목록 조회 |
| **G. 채팅** | `GET` | `/api/v1/chat/rooms/{roomId}/messages` | O | 채팅방 메시지 내역 조회 |
| **G. 채팅** | `POST` | `/api/v1/chat/rooms/{roomId}/messages` | O | 메시지 전송 (WebSocket 실시간 브로드캐스트 포함) |
| **G. 채팅** | `POST` | `/api/v1/chat/rooms/{roomId}/companion-request` | O | 채팅방 내 동행 신청 (시스템 메시지 기록) |
| **G. 채팅(WS)** | `WS` | `/api/v1/chat/ws/{roomId}?token=...` | O | 실시간 1:1 WebSocket 채팅 |

---

## 2. 도메인별 cURL 호출 예시

### 0) 개발용 JWT 로그인
```bash
curl -X POST http://localhost:8000/api/v1/auth/dev-login \
  -H "Content-Type: application/json" \
  -d '{"userId": "user_demo_001", "email": "demo@korail-talk.kr", "name": "김코레일"}'
```

### A. 홈 승차권 예매 & 열차 조회
```bash
# 1. 기차역 목록
curl http://localhost:8000/api/v1/stations

# 2. 열차 시간표 조회 (대전 -> 강릉)
curl "http://localhost:8000/api/v1/trains/schedules?from=%EB%8C%80%EC%A0%84&to=%EA%B0%95%EB%A6%89&departDate=2026-12-20&departTime=09:00&adults=1&children=0&seniors=0"

# 3. 가장 빠른 열차 왕복 간편구매
curl -X POST http://localhost:8000/api/v1/tickets/quick-buy \
  -H "Content-Type: application/json" \
  -H "X-Test-User-Id: user_demo_001" \
  -d '{
    "from": "대전",
    "to": "강릉",
    "departDate": "2026-12-20",
    "departTime": "09:00",
    "adults": 1,
    "children": 0,
    "seniors": 0,
    "isRoundTrip": true,
    "returnDate": "2026-12-21",
    "returnTime": "17:00"
  }'
```

### B. 홈 부가 서비스 안내
```bash
# 1. 역사 길안내
curl "http://localhost:8000/api/v1/services/station-guide?station=%EC%84%9C%EC%9A%B8"

# 2. 실시간 열차 운행 위치
curl "http://localhost:8000/api/v1/services/train-location?from=%EB%8C%80%EC%A0%84&to=%EA%B0%95%EB%A6%89"

# 3. 역사 주차장 잔여면 및 할인 안내
curl "http://localhost:8000/api/v1/services/parking?station=%EB%8C%80%EC%A0%84"

# 4. 공항버스 연계 노선 안내
curl "http://localhost:8000/api/v1/services/airport-bus?station=%EC%84%9C%EC%9A%B8"
```

### C. 여행 프로필 & 본인인증
```bash
# 1. 내 프로필 조회
curl http://localhost:8000/api/v1/profile/me \
  -H "X-Test-User-Id: user_demo_001"

# 2. 내 프로필 생성/수정
curl -X PUT http://localhost:8000/api/v1/profile/me \
  -H "Content-Type: application/json" \
  -H "X-Test-User-Id: user_demo_001" \
  -d '{
    "name": "김코레일",
    "nickname": "기차러버",
    "gender": "M",
    "birth": "1997-05-14",
    "region": "서울",
    "intro": "기차 창밖 풍경과 로컬 맛집 탐방을 좋아해요!",
    "mbti": "ENFP",
    "wakeUp": "morning",
    "food": ["한식", "양식"],
    "etc": ["금연", "금주"],
    "avatarSeed": "K"
  }'

# 3. 본인인증 조회 / 완료 처리
curl http://localhost:8000/api/v1/auth/verify -H "X-Test-User-Id: user_demo_001"
curl -X POST http://localhost:8000/api/v1/auth/verify \
  -H "Content-Type: application/json" \
  -H "X-Test-User-Id: user_demo_001" \
  -d '{"name": "김코레일"}'
```

### D. ko-trip (AI 여행 코스 & 패키지 추천)
```bash
# 1. AI 자유여행 일정표 + 가는/오는 승차권 생성
curl -X POST http://localhost:8000/api/v1/recommend/itinerary \
  -H "Content-Type: application/json" \
  -d '{
    "travelType": "FREE",
    "region1": "서울 강남구",
    "region2": "강원 강릉시",
    "period": "1박2일",
    "purposes": ["관광보다 먹방"],
    "intensity": "여유",
    "people": "단둘이",
    "startDate": "2026-12-20",
    "endDate": "2026-12-21"
  }'

# 2. 패키지 추천 리스트 조회 (가격 낮은순)
curl -X POST http://localhost:8000/api/v1/recommend/packages \
  -H "Content-Type: application/json" \
  -d '{
    "region": "강원 강릉시",
    "period": "1박2일",
    "purposes": ["관광보다 먹방"],
    "sort": "price_asc",
    "page": 1,
    "size": 10
  }'
```

### E. 나의 티켓 & 혜택·정기권
```bash
# 1. 내 티켓 목록 조회
curl http://localhost:8000/api/v1/tickets -H "X-Test-User-Id: user_demo_001"

# 2. 패키지 예약 생성
curl -X POST http://localhost:8000/api/v1/tickets \
  -H "Content-Type: application/json" \
  -H "X-Test-User-Id: user_demo_001" \
  -d '{
    "kind": "PACKAGE",
    "packageId": "pkg_gangneung_food_1n2d",
    "title": "[KTX-이음 왕복] 강릉 중앙시장 먹방 & 안목 커피거리 1박2일",
    "date": "2026-12-20",
    "price": 189000,
    "passengers": 2
  }'

# 3. 구매 이력 조회
curl http://localhost:8000/api/v1/tickets/purchase-history -H "X-Test-User-Id: user_demo_001"

# 4. 혜택 목록 조회 & 발급
curl http://localhost:8000/api/v1/benefits -H "X-Test-User-Id: user_demo_001"
curl -X POST http://localhost:8000/api/v1/benefits/ben_naeilro_pass/claim -H "X-Test-User-Id: user_demo_001"
```

### F. ko-mate (여행 메이트 모집글 & 매칭)
```bash
# 1. 모집글 목록 조회 (강릉 필터)
curl "http://localhost:8000/api/v1/mate/posts?region=%EA%B0%95%EB%A6%89"

# 2. 모집글 상세 조회 (내 프로필과 매칭 점수 포함)
curl http://localhost:8000/api/v1/mate/posts/post_gangneung_001 \
  -H "X-Test-User-Id: user_demo_001"

# 3. AI 모집글 초안 생성
curl -X POST http://localhost:8000/api/v1/mate/posts/ai-draft \
  -H "Content-Type: application/json" \
  -d '{
    "step1": {
      "region": "강원 강릉시",
      "period": "1박2일",
      "start": "2026-12-20",
      "end": "2026-12-21",
      "people": "2명",
      "intensity": "여유",
      "budget": "20만원대",
      "purpose": "관광보다 먹방"
    },
    "step2": {
      "preferredGender": "무관",
      "preferredAgeGroup": "20~30대",
      "mateTypes": ["사진 찍는 걸 좋아해요", "계획형(J)"],
      "smoking": "비흡연 선호",
      "drinking": "가볍게 한잔"
    }
  }'

# 4. 매칭 신청 (1:1 채팅방 자동 생성)
curl -X POST http://localhost:8000/api/v1/mate/posts/post_busan_002/match \
  -H "X-Test-User-Id: user_demo_001"
```

### G. 1:1 채팅 (REST & WebSocket)
```bash
# 1. 내 채팅방 목록 조회
curl http://localhost:8000/api/v1/chat/rooms -H "X-Test-User-Id: user_demo_001"

# 2. 채팅방 메시지 내역 조회
curl http://localhost:8000/api/v1/chat/rooms/room_demo_001/messages \
  -H "X-Test-User-Id: user_demo_001"

# 3. 메시지 전송
curl -X POST http://localhost:8000/api/v1/chat/rooms/room_demo_001/messages \
  -H "Content-Type: application/json" \
  -H "X-Test-User-Id: user_demo_001" \
  -d '{"text": "강릉 중앙시장 닭강정 꼭 먹어봐요!"}'

# 4. 채팅방 내 동행 신청 (시스템 메시지 기록)
curl -X POST http://localhost:8000/api/v1/chat/rooms/room_demo_001/companion-request \
  -H "Content-Type: application/json" \
  -H "X-Test-User-Id: user_demo_001" \
  -d '{}'
```

#### WebSocket 연결 예시 (Next.js 프론트엔드)
```ts
const ws = new WebSocket(
  `ws://localhost:8000/api/v1/chat/ws/${roomId}?token=${accessToken}`
  // 또는 개발용: `ws://localhost:8000/api/v1/chat/ws/${roomId}?testUserId=user_demo_001`
);

ws.onmessage = (event) => {
  const { event: type, data } = JSON.parse(event.data);
  if (type === "new_message") {
    // data: { id, roomId, from: "me" | "other" | "system", text, ts }
    console.log("새 메시지:", data);
  }
};

// 일반 메시지 전송
ws.send(JSON.stringify({ type: "message", text: "안녕하세요!" }));

// 동행 신청 전송
ws.send(JSON.stringify({ type: "companion_request" }));
```
