from typing import List
from prisma.models import Ticket, User

from app.core.database import db
from app.core.exceptions import AppException
from app.schemas.ticket import BenefitOut, QuickBuyRequest, TicketCreateRequest, TicketOut
from app.services import train_service


def _to_ticket_out(t: Ticket) -> TicketOut:
    return TicketOut(
        id=t.id,
        trainNo=t.trainNo,
        departTime=t.departTime,
        arriveTime=t.arriveTime,
        **{"from": t.fromStation, "to": t.toStation},
        date=t.date,
        price=t.price,
        kind=t.kind,  # type: ignore[arg-type]
        title=t.title,
        createdAt=t.createdAt.isoformat(),
    )


async def list_my_tickets(user: User) -> List[TicketOut]:
    tickets = await db.ticket.find_many(
        where={"userId": user.id, "status": "CONFIRMED"},
        order={"createdAt": "desc"},
    )
    return [_to_ticket_out(t) for t in tickets]


async def create_ticket(user: User, req: TicketCreateRequest) -> dict:
    created_tickets: List[TicketOut] = []

    if req.kind == "PACKAGE":
        title = req.title
        price = req.price
        if req.packageId:
            pkg = await db.travelpackage.find_unique(where={"id": req.packageId})
            if pkg:
                title = title or pkg.title
                price = price or pkg.price
        t = await db.ticket.create(
            data={
                "userId": user.id,
                "kind": "PACKAGE",
                "title": title or "코레일 여행 패키지",
                "date": req.date,
                "price": price,
                "passengers": req.passengers,
                "packageId": req.packageId,
            }
        )
        out = _to_ticket_out(t)
        created_tickets.append(out)
        return {
            **out.model_dump(by_alias=True),
            "tickets": [out.model_dump(by_alias=True)],
        }

    # TRAIN ticket (one-way or round-trip)
    origin = train_service.normalize_station_name(req.from_station or "") if req.from_station else None
    dest = train_service.normalize_station_name(req.to_station or "") if req.to_station else None
    default_title = req.title or (f"{origin} → {dest} 승차권" if origin and dest else "열차 승차권")

    outbound = await db.ticket.create(
        data={
            "userId": user.id,
            "kind": "TRAIN",
            "title": default_title,
            "trainNo": req.trainNo,
            "departTime": req.departTime,
            "arriveTime": req.arriveTime,
            "fromStation": origin,
            "toStation": dest,
            "date": req.date,
            "price": req.price,
            "passengers": req.passengers,
        }
    )
    outbound_out = _to_ticket_out(outbound)
    created_tickets.append(outbound_out)

    if req.isRoundTrip:
        inbound = await db.ticket.create(
            data={
                "userId": user.id,
                "kind": "TRAIN",
                "title": f"{dest} → {origin} 오는 승차권" if origin and dest else "오는 열차 승차권",
                "trainNo": req.returnTrainNo or req.trainNo,
                "departTime": req.returnDepartTime or "18:00",
                "arriveTime": req.returnArriveTime or "20:00",
                "fromStation": dest,
                "toStation": origin,
                "date": req.returnDate or req.date,
                "price": req.returnPrice if req.returnPrice is not None else req.price,
                "passengers": req.passengers,
            }
        )
        created_tickets.append(_to_ticket_out(inbound))

    return {
        **outbound_out.model_dump(by_alias=True),
        "tickets": [item.model_dump(by_alias=True) for item in created_tickets],
    }


async def quick_buy_ticket(user: User, req: QuickBuyRequest) -> dict:
    total_passengers = req.adults + req.children + req.seniors
    if total_passengers <= 0:
        raise AppException(400, "INVALID_PASSENGERS", "탑승 인원은 최소 1명 이상이어야 합니다.")

    if req.isRoundTrip and not req.returnDate:
        raise AppException(400, "RETURN_DATE_REQUIRED", "왕복 예매 시 오는 날(returnDate)을 입력해 주세요.")

    outbound_sched = await train_service.find_earliest_schedule(
        from_station=req.from_station,
        to_station=req.to_station,
        depart_date=req.departDate,
        depart_time=req.departTime,
        adults=req.adults,
        children=req.children,
        seniors=req.seniors,
    )

    created: List[TicketOut] = []

    # Decrement seat count if seeded in DB
    if not outbound_sched.id.startswith("dyn_"):
        await db.trainschedule.update(
            where={"id": outbound_sched.id},
            data={"seatsLeft": {"decrement": total_passengers}},
        )

    out_ticket = await db.ticket.create(
        data={
            "userId": user.id,
            "kind": "TRAIN",
            "title": f"{outbound_sched.from_station} → {outbound_sched.to_station} 간편구매",
            "trainNo": outbound_sched.trainNo,
            "departTime": outbound_sched.departTime,
            "arriveTime": outbound_sched.arriveTime,
            "fromStation": outbound_sched.from_station,
            "toStation": outbound_sched.to_station,
            "date": req.departDate,
            "price": outbound_sched.price,
            "passengers": total_passengers,
        }
    )
    created.append(_to_ticket_out(out_ticket))

    if req.isRoundTrip and req.returnDate:
        return_sched = await train_service.find_earliest_schedule(
            from_station=req.to_station,
            to_station=req.from_station,
            depart_date=req.returnDate,
            depart_time=req.returnTime or "15:00",
            adults=req.adults,
            children=req.children,
            seniors=req.seniors,
        )
        if not return_sched.id.startswith("dyn_"):
            await db.trainschedule.update(
                where={"id": return_sched.id},
                data={"seatsLeft": {"decrement": total_passengers}},
            )
        in_ticket = await db.ticket.create(
            data={
                "userId": user.id,
                "kind": "TRAIN",
                "title": f"{return_sched.from_station} → {return_sched.to_station} 왕복 간편구매",
                "trainNo": return_sched.trainNo,
                "departTime": return_sched.departTime,
                "arriveTime": return_sched.arriveTime,
                "fromStation": return_sched.from_station,
                "toStation": return_sched.to_station,
                "date": req.returnDate,
                "price": return_sched.price,
                "passengers": total_passengers,
            }
        )
        created.append(_to_ticket_out(in_ticket))

    return {
        "isRoundTrip": req.isRoundTrip,
        "totalPrice": sum(t.price for t in created),
        "tickets": [t.model_dump(by_alias=True) for t in created],
    }


async def delete_ticket(user: User, ticket_id: str) -> dict:
    ticket = await db.ticket.find_unique(where={"id": ticket_id})
    if not ticket or ticket.userId != user.id:
        raise AppException(404, "TICKET_NOT_FOUND", "취소할 예매 내역을 찾을 수 없습니다.")

    await db.ticket.delete(where={"id": ticket_id})
    return {"deleted": True, "ticketId": ticket_id}


async def get_purchase_history(user: User) -> dict:
    tickets = await db.ticket.find_many(
        where={"userId": user.id, "status": "CONFIRMED"},
        order={"createdAt": "desc"},
    )
    train_tickets = [t for t in tickets if t.kind == "TRAIN"]
    return {
        "hasPurchaseHistory": len(train_tickets) > 0,
        "totalTickets": len(tickets),
        "trainTicketCount": len(train_tickets),
        "lastPurchasedAt": tickets[0].createdAt.isoformat() if tickets else None,
    }


async def list_benefits(user: User) -> List[BenefitOut]:
    benefits = await db.benefit.find_many(order={"createdAt": "asc"})
    claims = await db.userbenefitclaim.find_many(where={"userId": user.id})
    claim_map = {c.benefitId: c for c in claims}

    history = await get_purchase_history(user)
    has_history = history["hasPurchaseHistory"]

    results: List[BenefitOut] = []
    for b in benefits:
        claim = claim_map.get(b.id)
        eligible = (not b.requiresPurchaseHistory) or has_history
        results.append(
            BenefitOut(
                id=b.id,
                title=b.title,
                subtitle=b.subtitle,
                category=b.category,
                discountText=b.discountText,
                requiresPurchaseHistory=b.requiresPurchaseHistory,
                validUntil=b.validUntil,
                description=b.description,
                claimed=claim is not None,
                claimedAt=claim.claimedAt.isoformat() if claim else None,
                eligible=eligible,
            )
        )
    return results


async def claim_benefit(user: User, benefit_id: str) -> BenefitOut:
    benefit = await db.benefit.find_unique(where={"id": benefit_id})
    if not benefit:
        raise AppException(404, "BENEFIT_NOT_FOUND", "해당 혜택·정기권을 찾을 수 없습니다.")

    existing = await db.userbenefitclaim.find_unique(
        where={"userId_benefitId": {"userId": user.id, "benefitId": benefit_id}}
    )
    if existing:
        raise AppException(409, "BENEFIT_ALREADY_CLAIMED", "이미 발급받은 혜택입니다.")

    if benefit.requiresPurchaseHistory:
        history = await get_purchase_history(user)
        if not history["hasPurchaseHistory"]:
            raise AppException(
                400,
                "PURCHASE_HISTORY_REQUIRED",
                "승차권 구매 이력이 있는 고객만 발급받을 수 있는 혜택입니다.",
            )

    claim = await db.userbenefitclaim.create(
        data={"userId": user.id, "benefitId": benefit_id}
    )
    return BenefitOut(
        id=benefit.id,
        title=benefit.title,
        subtitle=benefit.subtitle,
        category=benefit.category,
        discountText=benefit.discountText,
        requiresPurchaseHistory=benefit.requiresPurchaseHistory,
        validUntil=benefit.validUntil,
        description=benefit.description,
        claimed=True,
        claimedAt=claim.claimedAt.isoformat(),
        eligible=True,
    )
