import random
from django.shortcuts import render, redirect
from .models import Ticket, WinningDraw

def lotto_main(request):
    # 1. 현재 응모 가능한 다음 회차 계산 (가장 최신 추첨 회차 + 1)
    latest_draw = WinningDraw.objects.all().order_by('-round_number').first()
    current_target_round = (latest_draw.round_number + 1) if latest_draw else 1

    if request.method == "POST":
        mode = request.POST.get("mode")
        
        # 자동 구매 (1~45 범위)
        if mode == "auto":
            nums = sorted(random.sample(range(1, 46), 6))
            numbers_str = ", ".join(map(str, nums))
            Ticket.objects.create(numbers=numbers_str, is_auto=True)
            
        # 수동 구매
        elif mode == "manual":
            manual_nums = request.POST.get("manual_nums")
            if manual_nums:
                Ticket.objects.create(numbers=manual_nums, is_auto=False)
        return redirect('lotto_main')

    # 모든 티켓 조회
    tickets = Ticket.objects.all().order_by('-created_at')
    
    # 각 티켓의 응모 회차 판별 및 등수 계산
    for ticket in tickets:
        # 티켓 생성 이전에 존재했던 추첨 수 + 1이 이 티켓의 응모 회차가 됨
        past_draws_count = WinningDraw.objects.filter(draw_date__lt=ticket.created_at).count()
        ticket_round = past_draws_count + 1
        ticket.display_round = ticket_round
        
        # 해당 회차의 당첨 번호 조회
        target_draw = WinningDraw.objects.filter(round_number=ticket_round).first()
        
        if target_draw:
            # 추첨이 완료된 경우 -> 번호 비교 및 등수 매기기
            try:
                win_set = set(map(int, [n.strip() for n in target_draw.numbers.split(',')]))
                user_set = set(map(int, [n.strip() for n in ticket.numbers.split(',')]))
                match_count = len(user_set & win_set)
                
                ticket.match_count = match_count
                
                # 등수 및 텍스트 설정
                if match_count == 6:
                    ticket.rank_text = "1등 당첨! 🎉"
                    ticket.rank_class = "rank-1"
                elif match_count == 5:
                    ticket.rank_text = "2등 당첨! 🥈"
                    ticket.rank_class = "rank-2"
                elif match_count == 4:
                    ticket.rank_text = "3등 당첨! 🥉"
                    ticket.rank_class = "rank-3"
                elif match_count == 3:
                    ticket.rank_text = "4등"
                    ticket.rank_class = "rank-normal"
                elif match_count == 2:
                    ticket.rank_text = "5등"
                    ticket.rank_class = "rank-normal"
                else:
                    ticket.rank_text = "낙첨"
                    ticket.rank_class = "rank-fail"
                    
                ticket.status_text = f"{ticket_round}회차 결과: {ticket.rank_text}"
            except:
                ticket.status_text = f"입력 형식 오류"
                ticket.rank_class = "rank-fail"
        else:
            # 아직 관리자가 추첨하지 않은 경우
            ticket.status_text = f"{ticket_round}회차 추첨 대기 중"
            ticket.rank_class = "rank-wait"

    return render(request, "lotto_app/main.html", {
        "tickets": tickets, 
        "latest_draw": latest_draw,
        "next_round": current_target_round
    })