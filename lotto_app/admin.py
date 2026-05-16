from django.contrib import admin
from .models import Ticket, WinningDraw

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'numbers', 'is_auto', 'get_ticket_round', 'get_result', 'created_at')
    list_filter = ('is_auto',)

    # 이 복권이 구매될 당시 타겟이었던 회차 계산
    def get_ticket_round(self, obj):
        past_draws = WinningDraw.objects.filter(draw_date__lt=obj.created_at).count()
        return f"{past_draws + 1}회차"
    get_ticket_round.short_description = "응모 회차"

    # 관리자 목록에 보일 등수 결과 계산
    def get_result(self, obj):
        past_draws = WinningDraw.objects.filter(draw_date__lt=obj.created_at).count()
        ticket_round = past_draws + 1
        
        target_draw = WinningDraw.objects.filter(round_number=ticket_round).first()
        if not target_draw:
            return "추첨 대기 중"
        try:
            win_set = set(map(int, [n.strip() for n in target_draw.numbers.split(',')]))
            user_set = set(map(int, [n.strip() for n in obj.numbers.split(',')]))
            match_count = len(user_set & win_set)
            
            if match_count == 6: return "1등 당첨 🎉"
            elif match_count == 5: return "2등 당첨 🥈"
            elif match_count == 4: return "3등 당첨 🥉"
            elif match_count == 3: return "4등"
            elif match_count == 2: return "5등"
            else: return "낙첨"
        except:
            return "형식 오류"
    get_result.short_description = "당첨 결과"

@admin.register(WinningDraw)
class WinningDrawAdmin(admin.ModelAdmin):
    list_display = ('round_number', 'numbers', 'draw_date')

admin.site.site_header = "❥6/45 로또 관리자 시스템❥"