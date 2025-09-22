# AWS KMS 테스트 도구 (Python, boto3)

이 리포지토리는 AWS KMS를 사용해 대칭 Customer Managed Key(CMK)를 생성하고, 로컬 `.env`에 저장된 데이터 키(평문)를 KMS로 암호화/복호화하는 간단한 스크립트를 제공합니다. DataKey 생성은 KMS의 `GenerateDataKey`를 사용하지 않고, 사용자가 준비한 값을 사용합니다.

## 구성
- Python 3.13 (동봉된 `venv` 사용 가능)
- 주요 의존성: `boto3`, `python-dotenv`
- 디렉터리
  - `src/kms_util.py`: 공용 유틸 (환경 로드, KMS 클라이언트 등)
  - `scripts/create_cmk.py`: 대칭 CMK 생성 및 별칭(alias) 설정
  - `scripts/encrypt_datakey.py`: `.env`의 데이터 키를 KMS로 암호화
  - `scripts/decrypt_datakey.py`: 암호문을 KMS로 복호화

## 준비 사항
1. 의존성 설치
   ```bash
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. `.env` 생성 및 설정
   ```bash
   cp .env.example .env
   # 편집 후 다음 변수 설정
   # AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION
   # KMS_KEY_ID 또는 KMS_KEY_ALIAS (둘 중 하나)
   # DATA_KEY_PLAINTEXT_B64 (base64 인코딩된 평문 데이터 키)
   ```
   - 데이터 키 만들기 예시(32바이트 랜덤):
     ```bash
     openssl rand -base64 32
     ```

## 사용 방법
### 1) CMK 생성(옵션)
이미 KMS 키가 있다면 이 단계는 생략 가능합니다.
```bash
python scripts/create_cmk.py
```
- 출력에 표시된 `KeyId` 또는 설정한 `KMS_KEY_ALIAS`를 `.env`에 기록하세요.

### 2) 데이터 키 암호화
```bash
python scripts/encrypt_datakey.py
```
- 입력: `.env`의 `DATA_KEY_PLAINTEXT_B64`
- 출력 파일(기본값):
  - `encrypted_datakey.bin` (바이너리)
  - `encrypted_datakey.b64` (Base64 텍스트)

### 3) 데이터 키 복호화
```bash
python scripts/decrypt_datakey.py
```
- 입력: 위 암호화 단계의 출력 파일 중 하나 또는 환경변수 `ENCRYPTED_DATAKEY_B64_VALUE`
- 출력: 표준 출력에 평문(Base64) 표시

## 주의 사항
- KMS 암복호화 시 동일한 EncryptionContext를 사용해야 합니다. 본 예제는 `{"purpose": "wrap-data-key"}`를 사용합니다.
- 액세스 키/시크릿 키는 `.env`에 보관되며, `.gitignore`에 의해 커밋되지 않습니다.
- 실제 운영 환경에서는 키 관리, 권한(특히 KMS 키 정책/IAM), 로깅 등을 강화해야 합니다.

## 환경 변수 목록
- AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION
- KMS_KEY_ID 또는 KMS_KEY_ALIAS (`alias/my-key` 형태 가능)
- DATA_KEY_PLAINTEXT_B64 (Base64 인코딩된 평문 바이트)
- ENCRYPTED_DATAKEY_BIN (기본값: `encrypted_datakey.bin`)
- ENCRYPTED_DATAKEY_B64 (기본값: `encrypted_datakey.b64`)
- ENCRYPTED_DATAKEY_B64_VALUE (선택: 파일 대신 직접 Base64 암호문 제공)

