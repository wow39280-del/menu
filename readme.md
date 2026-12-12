# 오늘 뭐 먹지? 음식 종류 룰렛

입력한 주소와 식사 인원, 그리고 40가지 음식 종류 중 룰렛으로 당첨된 항목을 바탕으로 **Google Gemini API**가 주변 전문점을 추천해 주는 Streamlit 웹 애플리케이션입니다.

---

## 주요 기능

1. **기준 위치 및 식사 인원 설정**
   - 도로명 주소, 동네명, 지하철역 등 원하는 기준 위치를 직접 입력할 수 있습니다.
   - 식사 인원수(1~20명)를 설정해 인원 규모에 맞는 식당을 추천받습니다.

2. **4개 카테고리 · 총 40종 음식 선택**
   - **한식 (10종)**: 국밥, 찌개, 전골, 구이, 비빔밥, 볶음, 백반, 수육·보쌈, 냉면·국수, 전·부침
   - **양식 (10종)**: 파스타, 피자, 햄버거, 리조또, 스테이크, 샌드위치, 샐러드, 그라탕, 오믈렛, 바베큐
   - **중식 (10종)**: 짜장면, 짬뽕, 볶음밥, 탕수육, 마라탕, 마라샹궈, 딤섬, 양꼬치, 깐풍기, 울면·우동
   - **일식 (10종)**: 초밥, 회, 덮밥, 돈카츠, 라멘, 우동, 소바, 규카츠, 텐동, 가라아게
   - **빠른 선택 지원**: 음식 종류 키워드 검색, 카테고리별 전체 담기/비우기, 랜덤 8개 채우기 기능을 제공합니다.

3. **인터랙티브 원형 음식 룰렛**
   - 각 음식 종류별 전용 SVG 아이콘과 라벨이 부채꼴 슬라이스에 배치됩니다.
   - 룰렛 정중앙의 **돌리기** 버튼을 클릭하면 룰렛 영역으로 자동 스크롤되며 부드러운 감속 애니메이션과 함께 회전합니다.

4. **Gemini AI 기반 주변 전문점 추천**
   - 당첨된 음식 종류를 주력 메뉴로 판매하는 전문점 최대 3곳을 추천합니다.
   - 각 식당의 예상 위치·거리감 및 추천 이유를 안내합니다.

---

## 프로젝트 파일 구성

```text
├── 메뉴정하기.py        # 메인 Streamlit 웹 애플리케이션
├── requirements.txt   # 파이썬 패키지 의존성 목록
├── packages.txt       # Streamlit Cloud 리눅스 OS 패키지 목록 (fonts-nanum)
├── README.md          # 프로젝트 설명서
└── .gitignore         # Git 추적 제외 목록 (.env 등)
```

---

## 로컬 실행 방법

### 1. 저장소 클론 및 패키지 설치
```bash
git clone https://github.com/사용자아이디/저장소이름.git
cd 저장소이름
pip install -r requirements.txt
```

### 2. 환경 변수 설정
프로젝트 루트 경로에 `.env` 파일을 생성하고 발급받은 Gemini API 키를 입력합니다. (앱 실행 후 화면 내 입력창에 직접 입력할 수도 있습니다.)
```env
geminikey=발급받은_Gemini_API_키
```

### 3. 앱 실행
```bash
streamlit run 메뉴정하기.py
```

---

## Streamlit Community Cloud 배포 방법

1. 이 저장소를 GitHub에 푸시합니다. (`.env` 파일은 `.gitignore`에 포함하여 업로드하지 않습니다.)
2. [Streamlit Community Cloud](https://share.streamlit.io)에 로그인 후 **Create app**을 클릭합니다.
3. **Repository**, **Branch(`main`)**, **Main file path(`메뉴정하기.py`)**를 선택합니다.
4. **Advanced settings → Secrets** 항목에 아래와 같이 API 키를 등록한 뒤 **Deploy**를 실행합니다.
   ```toml
   geminikey = "발급받은_Gemini_API_키"
   GEMINI_API_KEY = "발급받은_Gemini_API_키"
   ```

---

## 사용 기술

- **Python / Streamlit**: 웹 UI 구성 및 상태 관리
- **Custom HTML / CSS / SVG / JavaScript Component**: 중앙 버튼 일체형 원형 룰렛 애니메이션
- **Google GenAI SDK (`gemini-3.5-flash-lite`)**: 입력 주소 기반 음식 전문점 추천