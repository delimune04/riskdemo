# riskdemo — 지하수 섭취 경로 위해성평가 데모

오염된 지하수를 마셨을 때의 비발암 위해지수(HQ)와 초과 발암 위해도를 계산하고, 토양 오염이 지하수로 얼마나 녹아 나오는지(침출 계수)까지 이어서 계산하는 작은 파이썬 도구입니다. 학부연구생 때 참여한 오염부지 위해성평가 프로그램(RAPro)에서 다룬 계산 하나를 **공개 자료만으로** 다시 구현해 정리한 것입니다. 연구실·회사 자료와 코드는 쓰지 않았습니다.

## 계산식 (일반 텍스트)

거주자 수돗물 섭취, USEPA RSL 기본값 사용:

- 어린이 일일 섭취량(비발암) = C × IRW_c × EF × ED_c / (BW_c × 365 × ED_c)
- 위해지수 HQ = 어린이 일일 섭취량 / RfD
- 평생 일일 섭취량(발암) = C × IFW_adj / (365 × LT), IFW_adj = EF × (ED_c × IRW_c / BW_c + ED_a × IRW_a / BW_a)
- 발암 위해도 = 평생 일일 섭취량 × SF
- 기준 농도는 위 식을 HQ = 1 또는 위해도 = 10⁻⁶에 대해 거꾸로 푼 값

토양 → 지하수 침출(ASTM E2081 / RBCA Tool Kit 형식):

- LF = K_sw × SAM / LDF
- K_sw = ρ_s / (θ_ws + f_oc × K_oc × ρ_s + H × θ_as)
- LDF = 1 + V_gw × δ_gw / (I × W)
- δ_gw = min(b, √(0.0112 × W²) + b × (1 − exp(−I × W / (V_gw × b))))

| 기본값 (RSL User's Guide 거주자) | 값 |
| --- | --- |
| 노출 빈도 EF | 350 일/년 |
| 노출 기간 ED | 어린이 6년 + 성인 20년 |
| 체중 BW | 어린이 15 kg, 성인 80 kg |
| 음용수 섭취량 IRW | 어린이 0.78 L/일, 성인 2.5 L/일 |
| 수명 LT | 70년 |

## 실행

```bash
PYTHONPATH=src python -m riskdemo --chemical benzene --conc 0.005   # 지하수 0.005 mg/L
PYTHONPATH=src python -m riskdemo --chemical benzene --soil 1        # 토양 1 mg/kg → 침출 → 지하수
PYTHONPATH=src python -m unittest discover -s tests -v               # 테스트 12개
```

## 검증

- 질산염(RfD 1.6 mg/kg-일)의 비발암 기준 농도: 1.6 × 15 × 365 / (350 × 0.78) = 32.1 mg/L. EPA RSL 수돗물 표의 질산염 값(3.2E+04 µg/L)과 같은 크기인지 표에서 다시 확인하세요.
- 기준 농도에서 HQ = 1, 발암 위해도 = 10⁻⁶이 되는지, 농도와 위해도가 비례하는지 테스트로 확인합니다.
- 벤젠의 섭취 경로만 계산한 기준 농도(1.4 µg/L)는 RSL 수돗물 값보다 높게 나옵니다. RSL은 흡입·피부 접촉까지 더하기 때문입니다.

## 한계

- 섭취 경로 하나만 다룹니다. 피부 접촉, 휘발성 물질의 흡입, 변이원성 물질의 나이 가중치는 없습니다.
- `chemicals.py`의 독성값과 물성은 예시입니다. 실제로 쓰기 전에 최신 IRIS·RSL 표와 맞춰 보세요.
- 정상상태 침출 모델이라 시간에 따른 오염 이동은 다루지 않습니다.
- 혼합대 두께 식은 EPA 토양 선별 지침 형식(1 − exp)을 따랐습니다. 예전에 손으로 옮겨 적은 식에는 부호가 1 + exp로 적혀 있었는데, 그렇게 쓰면 계산값이 항상 대수층 두께 이상이 되어 혼합대가 늘 대수층 두께로 고정되므로, 원 지침과 대조해 고쳤습니다.

## 참고 자료

- [USEPA Regional Screening Levels User's Guide](https://www.epa.gov/risk/regional-screening-levels-rsls-users-guide)
- [USEPA RSL Equations](https://www.epa.gov/risk/regional-screening-levels-rsls-equations)
- ASTM E2081 Standard Guide for Risk-Based Corrective Action; USEPA Soil Screening Guidance (1996)

MIT License.
