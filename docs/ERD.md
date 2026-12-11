# 코레일톡 여행상품·패스 백엔드 DB ERD 및 테이블 스키마

데이터베이스는 **PostgreSQL + Prisma (`prisma-client-py`)** 기준으로 설계되었으며, 실제 스키마 파일은 [`prisma/schema.prisma`](../prisma/schema.prisma)에 정의되어 있습니다.

## 1. Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    User ||--o| TravelProfile : "has"
    User ||--o{ Ticket : "books"
    User ||--o{ UserBenefitClaim : "claims"
    Benefit ||--o{ UserBenefitClaim : "claimed_by"
    User ||--o{ MatePost : "authors"
    User ||--o{ MateMatch : "applies"
    MatePost ||--o{ MateMatch : "receives"
    MatePost ||--o{ ChatRoom : "spawns"
    User ||--o{ ChatRoom : "participates_as_A"
    User ||--o{ ChatRoom : "participates_as_B"
    ChatRoom ||--o{ ChatMessage : "contains"
    User ||--o{ ChatMessage : "sends"

    Station ||--o| StationGuide : "has"
    Station ||--o| StationParking : "has"
    Station ||--o{ AirportBusRoute : "connects"

    User {
        string id PK
        string email UK
        string name
        boolean isVerified
        datetime verifiedAt
        datetime createdAt
        datetime updatedAt
    }

    TravelProfile {
        string id PK
        string userId FK_UK
        string name
        string nickname
        string gender
        string birth
        string region
        string intro
        string mbti
        string wakeUp
        string[] food
        string[] etc
        string avatarSeed
    }

    Station {
        string id PK
        string code UK
        string name UK
        string region
        string lineName
        boolean isMajor
        int displayOrder
    }

    TrainSchedule {
        string id PK
        string trainType
        string trainNo
        string fromStation
        string toStation
        string departTime
        string arriveTime
        int durationMin
        string durationText
        int price
        int seatsLeft
        string badge
        string currentStation
        string nextStation
        int delayMinutes
        string statusText
    }

    StationGuide {
        string id PK
        string stationId FK_UK
        json platforms
        json lockers
        json facilities
        string notice
    }

    StationParking {
        string id PK
        string stationId FK_UK
        string lotName
        int totalSpaces
        int availableSpaces
        string baseFeeText
        int dailyMaxFee
        int ticketDiscountRate
        string ticketDiscountNote
    }

    AirportBusRoute {
        string id PK
        string stationId FK
        string routeNo
        string airportName
        string boardingPoint
        string intervalMin
        string firstBusTime
        string lastBusTime
        int fare
        string durationText
    }

    TravelPackage {
        string id PK
        string title
        string region
        string period
        string[] purposes
        int price
        string provider
        string description
        string[] highlights
        string thumbnailUrl
    }

    Ticket {
        string id PK
        string userId FK
        string kind
        string title
        string trainNo
        string departTime
        string arriveTime
        string fromStation
        string toStation
        string date
        int price
        int passengers
        string packageId
        string status
        datetime createdAt
    }

    Benefit {
        string id PK
        string title
        string subtitle
        string category
        string discountText
        boolean requiresPurchaseHistory
        string validUntil
        string description
    }

    UserBenefitClaim {
        string id PK
        string userId FK
        string benefitId FK
        datetime claimedAt
    }

    MatePost {
        string id PK
        string authorId FK
        string title
        string desc
        string nickname
        string ageGroup
        string gender
        string start
        string end
        string daysText
        string region
        string period
        string people
        string intensity
        string budget
        string purpose
        string[] mateTypes
        string companionSummary
        string[] authorTags
        string[] purposeImages
    }

    MateMatch {
        string id PK
        string postId FK
        string applicantId FK
        string status
        datetime createdAt
    }

    ChatRoom {
        string id PK
        string postId FK
        string userAId FK
        string userBId FK
        string lastText
        datetime updatedAt
    }

    ChatMessage {
        string id PK
        string roomId FK
        string senderId FK
        boolean isSystem
        string text
        datetime createdAt
    }
```

## 2. 주요 테이블 및 인덱스 요약

| 테이블명 | 도메인 | 설명 | 주요 인덱스 / 제약조건 |
| :--- | :--- | :--- | :--- |
| `User` | 인증/회원 | 사용자 계정 및 본인인증 상태 (`isVerified`) | `email` UNIQUE |
| `TravelProfile` | 프로필 | 여행 성향(MBTI, 기상, 음식, 기타 태그) | `userId` UNIQUE (1:1) |
| `Station` | 홈 예매 | 전국 주요 기차역 메타데이터 | `code`, `name` UNIQUE |
| `TrainSchedule` | 홈 예매/위치 | 열차 시간표, 운임, 잔여석 및 실시간 위치/지연 정보 | `(fromStation, toStation, departTime)` INDEX |
| `StationGuide` | 부가서비스 | 승강장, 물품보관함, 편의시설 (JSONB) | `stationId` UNIQUE |
| `StationParking` | 부가서비스 | 역사 주차장 잔여면 및 승차권 할인 요금 | `stationId` UNIQUE |
| `AirportBusRoute` | 부가서비스 | 역사 연계 공항버스 노선·배차·요금 | `stationId` FK |
| `TravelPackage` | ko-trip | AI/필터 추천 대상 여행 패키지 상품 | `(region, period)` INDEX |
| `Ticket` | 나의 티켓 | 승차권(`TRAIN`) 및 패키지(`PACKAGE`) 예매 내역 | `(userId, createdAt)` INDEX |
| `Benefit` | 혜택·정기권 | 패스/쿠폰/할인 혜택 마스터 | - |
| `UserBenefitClaim` | 혜택·정기권 | 사용자별 혜택 발급 이력 (중복 발급 방지) | `(userId, benefitId)` UNIQUE |
| `MatePost` | ko-mate | 여행 메이트 모집글 | `(region, period, people)` INDEX |
| `MateMatch` | ko-mate | 모집글 매칭 신청 및 동행 상태 관리 | `(postId, applicantId)` UNIQUE |
| `ChatRoom` | 1:1 채팅 | 매칭으로 생성된 1:1 채팅방 | `(postId, userAId, userBId)` UNIQUE, `(userAId, updatedAt)`, `(userBId, updatedAt)` |
| `ChatMessage` | 1:1 채팅 | 일반 메시지 및 동행 신청 시스템 메시지 | `(roomId, createdAt)` INDEX |
