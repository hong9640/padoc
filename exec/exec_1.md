# Gitlab 소스 클론 이후 빌드 및 배포할 수 있도록 정리한 문서

## 사용한 jvm, 웹서버, was 제품 등의 종류와 설정 값, 버전(IDE버전 포함)
- Python 인터프리터 : Python 3.11.9
- 웹서버 (Web Server): Nginx 1.29.1
- WAS : Uvicorn 0.35.0
- 컨테이너 : Docker Engine 28.3.2
- IDE : Visual Studio Code 1.103.1

## DB 접속 정보 등 프로젝트(ERD)에 활용되는 주요 계정 및 프로퍼티가 정의된 파일 목록
### .env
- 데이터베이스 접속 정보(사용자, 비밀번호, 호스트, 포트), JWT 시크릿 키, 외부 서비스 API 키 등 모든 민감 정보를 정의하는 파일입니다. 이 파일은 .gitignore에 추가하여 Git 저장소에 포함되지 않도록 관리합니다.

### app/db.py
- .env 파일의 DB 관련 변수를 읽어 데이터베이스 엔진과 세션을 생성하고, 앱 전체에 DB 연결을 제공하는 파일.

### docker-compose.yml
- env_file 속성을 사용하여 .env 파일의 내용을 각 서비스 컨테이너의 환경 변수로 주입하는 파일입니다. Docker 환경에서도 안전하게 설정값을 사용할 수 있도록 합니다.