from django.db import models
from django.contrib.auth.models import User

# 사용자가 구매한 복권 정보 [cite: 503]
class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    numbers = models.CharField(max_length=100) # 선택한 6개 번호 [cite: 514]
    is_auto = models.BooleanField(default=False) # 자동 생성 여부
    created_at = models.DateTimeField(auto_now_add=True)

# 관리자가 입력하는 당첨 번호 [cite: 504]
class WinningDraw(models.Model):
    round_number = models.IntegerField(unique=True)
    numbers = models.CharField(max_length=100)
    draw_date = models.DateTimeField(auto_now_add=True)