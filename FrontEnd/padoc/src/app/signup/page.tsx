"use client";

import { useState } from 'react';
import Label from '@/components/atoms/label';
import TextInputForm from '@/components/atoms/textInputForm';
import PasswordInputForm from '@/components/atoms/passwordInputForm';
import SubmitButton from '@/components/atoms/submitButton';
import MoveButton from '@/components/atoms/moveButton';
import CheckPassword from '@/components/atoms/checkPassword';

import styles from './signup.module.css';



export default function SignupPage() {
  const [accountType, setAccountType] = useState<'patient' | 'doctor'>('patient');
  const [loginId, setLoginId] = useState('');
  const [pwd, setPwd] = useState('');
  const [pwdCheck, setPwdCheck] = useState('');
  const [fullName, setFullName] = useState('');
  const [phone, setPhone] = useState('');
  const [email, setEmail] = useState('');
  const [address, setAddress] = useState('');
  const [gender, setGender] = useState<'male' | 'female'>('male');
  const [age, setAge] = useState<number>(0);
  const [ageError, setAgeError] = useState<string | null>(null);
  const [licenseId, setLicenseId] = useState('');
  const [idCheckMessage, setIdCheckMessage] = useState<string | null>(null);
  const [isIdChecked, setIsIdChecked] = useState(false);
  const [licenseCheckMessage, setLicenseCheckMessage] = useState<string | null>(null);
  const [isLicenseChecked, setIsLicenseChecked] = useState(false);

  const isPasswordMatched =
    pwd === '' && pwdCheck === '' ? undefined : pwd === pwdCheck;

  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL;

  const url =
    accountType === 'doctor'
      ? beApiUrl + "/auth/doctors"
      : beApiUrl + "/auth/patients";

  const handleSuccess = () => {
    alert('회원가입이 완료되었습니다.');
    window.location.href = '/';
  };

  const handleError = () => {
    alert('회원가입에 실패했습니다.');
  };

  const handleSubmit = async () => {
    if (!isIdChecked) {
      alert('아이디 중복 확인을 해주세요.');
      return;
    }
    if (!isPasswordMatched) {
      alert('비밀번호가 일치하지 않습니다.');
      return;
    }
    if (accountType === 'doctor' && !isLicenseChecked) {
      alert('의사 면허 확인을 완료해주세요.');
      return;
    }

    const payload: Record<string, any> = {
      login_id: loginId,
      full_name: fullName,
      email,
      phone_number: phone,
      role: accountType,
      address,
      gender,
      age,
      password: pwd,
    };

    if (accountType === 'doctor') {
      payload.valid_license_id = licenseId;
      payload.is_verified = true;
    }

    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const errText = await response.text();
        throw new Error(errText || '회원가입 실패');
      }

      await response.json();
      handleSuccess();
    } catch (err) {
      handleError();
    }
  };

  const handleCheckDuplicateId = async () => {
    if (!loginId) {
      setIdCheckMessage('아이디를 입력해주세요.');
      return;
    }

    try {
      const res = await fetch(beApiUrl + '/auth/check-duplicate-id', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ login_id: loginId }),
      });

      if (!res.ok) throw new Error('요청 실패');

      const result = await res.json();
      if (result.result) {
        setIsIdChecked(true);
        setIdCheckMessage('✅ ' + result.message);
      } else {
        setIsIdChecked(false);
        setIdCheckMessage('❌ ' + result.message);
      }
    } catch (err) {
      setIsIdChecked(false);
      setIdCheckMessage('❌ 중복 확인 중 오류가 발생했습니다.');
    }
  };

  const handleCheckDoctorLicense = async () => {
    if (!licenseId) {
      setLicenseCheckMessage('면허번호를 입력해주세요.');
      return;
    }

    try {
      const res = await fetch(beApiUrl + '/auth/verify-doctor-license', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ valid_license_id: licenseId }),
      });

      if (!res.ok) throw new Error('요청 실패');

      const result = await res.json();
      if (result.result) {
        setIsLicenseChecked(true);
        setLicenseCheckMessage('✅ ' + result.message);
      } else {
        setIsLicenseChecked(false);
        setLicenseCheckMessage('❌ ' + result.message);
      }
    } catch (err) {
      setIsLicenseChecked(false);
      setLicenseCheckMessage('❌ 면허 확인 중 오류가 발생했습니다.');
    }
  };

  // age 입력 처리 함수
  const handleAgeChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    if (/^\d*$/.test(value)) {
      setAge(Number(value));
      setAgeError(null);
    } else {
      setAgeError('숫자만 입력해주세요.');
    }
  };

  return (
    <div
      style={{
        padding: '3rem',               // 변경: 48px padding
        maxWidth: '900px',             // 변경: 최대너비 900px
        margin: '1rem auto',
        border: '1px solid #ccc',      // 변경: border 색
        borderRadius: '24px',          // 변경: radius 24px
        backgroundColor: '#f4f6f9',
      }}
    >
      {/* 대형 타이틀은 CSS 모듈로 조절 */}
      <h1
        className={styles.largeTitle}
        style={{
          textAlign: 'center',
          marginBottom: '1.5rem',
          fontSize: '2.5rem',    // 40px
          fontWeight: 700,       // 볼드
          color: '#1E3A8A',      // PaDoc 메인 컬러
        }}
      >
        회원가입
      </h1>

      {/* 계정 유형 토글 */}
      <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '1.5rem' }}>
        <button
          onClick={() => setAccountType('patient')}
          style={{
            flex: 1,
            padding: '0.5rem 1.5rem',
            backgroundColor: accountType === 'patient' ? '#1C2A53' : '#eee',
            color: accountType === 'patient' ? '#fff' : '#000',
            borderTopLeftRadius: '10px',
            borderBottomLeftRadius: '10px',
            border: '1px solid #1C2A53',
            cursor: 'pointer',
            fontSize: '1.7rem',
          }}
        >
          일반 계정
        </button>
        <button
          onClick={() => setAccountType('doctor')}
          style={{
            flex: 1,
            padding: '0.5rem 1.5rem',
            backgroundColor: accountType === 'doctor' ? '#1C2A53' : '#eee',
            color: accountType === 'doctor' ? '#fff' : '#000',
            borderTopRightRadius: '10px',
            borderBottomRightRadius: '10px',
            border: '1px solid #1C2A53',
            cursor: 'pointer',
            fontSize: '1.7rem',
          }}
        >
          의사 계정
        </button>
      </div>

      {/* 필수 정보 섹션 (다크 배경) */}
      <div style={{
        backgroundColor: '#1C2A53',
        color: '#fff',
        padding: '1rem',
        borderRadius: '10px',
        marginBottom: '1.5rem',
      }}>
        <Label className={styles.largeLabel} color="white" fontSize="1.5rem" fontFamily="Arial" fontStyle="normal">아이디</Label>
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center', marginBottom: '0.75rem' }}>
          <TextInputForm onChange={e => { setLoginId(e.target.value); setIsIdChecked(false); setIdCheckMessage(null); }} />
          <MoveButton
            value="중복확인"
            onClick={handleCheckDuplicateId}
            width="90px"
            height="40px"
            fontSize="1rem"
            backgroundColor="#007bff"
            color="#fff"
          />
        </div>
        {idCheckMessage && (
          <p style={{
            color: isIdChecked ? '#A5D6A7' : '#EF9A9A',
            fontSize: '0.9rem',
            marginBottom: '1rem',
          }}>
            {idCheckMessage}
          </p>
        )}

        <Label className={styles.largeLabel} color="white" fontSize="1.5rem" fontFamily="Arial" fontStyle="normal">비밀번호</Label>
        <PasswordInputForm value={pwd} onChange={(e) => setPwd(e.target.value)} />

        <Label className={styles.largeLabel} color="white" fontSize="1.5rem" fontFamily="Arial" fontStyle="normal">비밀번호 확인</Label>
        <PasswordInputForm value={pwdCheck} onChange={(e) => setPwdCheck(e.target.value)} />

        <CheckPassword isMatched={isPasswordMatched} />

        <Label className={styles.largeLabel} color="white" fontSize="1.5rem" fontFamily="Arial" fontStyle="normal">이름</Label>
        <TextInputForm onChange={e => setFullName(e.target.value)} />

        {accountType === 'doctor' && (
          <>
            <Label className={styles.largeLabel} color="white" fontSize="1.5rem" fontFamily="Arial" fontStyle="normal">검사자 인증번호</Label>
            <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center', marginBottom: '0.75rem' }}>
              <TextInputForm onChange={e => setLicenseId(e.target.value)} />
              <button
                onClick={handleCheckDoctorLicense}
                style={{
                  width: '90px',
                  height: '40px',
                  backgroundColor: '#fff',
                  color: '#1C2A53',
                  border: 'none',
                  borderRadius: '5px',
                  fontWeight: 'bold',
                  cursor: 'pointer',
                }}
              >
                확인요청
              </button>
            </div>
            {licenseCheckMessage && (
              <p style={{
                color: isLicenseChecked ? '#A5D6A7' : '#EF9A9A',
                fontSize: '0.9rem',
                marginBottom: '1rem',
              }}>
                {licenseCheckMessage}
              </p>
            )}
            <p style={{ color: 'salmon', fontSize: '1rem' }}>
              의료인 면허 정보를 입력하세요.<br />
              네트워크 상황에 따라 시간이 소요될 수 있습니다.
            </p>
          </>
        )}
      </div>

      {/* 선택사항 섹션 */}
      <div style={{
        backgroundColor: '#1C2A53',
        color: '#fff',
        padding: '1rem',
        borderRadius: '10px',
        marginBottom: '2rem',
      }}>
        <Label className={styles.largeLabel} color="white" fontSize="1.5rem" fontFamily="Arial" fontStyle="normal">성별</Label>
        <select
          onChange={e => setGender(e.target.value as any)}
          style={{
            width: '100%',
            padding: '0.5rem',
            borderRadius: '5px',
            border: '1px solid #ccc',
            fontSize: '1.5rem',
          }}
        >
          <option value="male" style={{ color: '#000', fontSize: '1.5rem' }}>남성</option>
          <option value="female" style={{ color: '#000', fontSize: '1.5rem' }}>여성</option>
        </select>

        <Label className={styles.largeLabel} color="white" fontSize="1.5rem" fontFamily="Arial" fontStyle="normal">나이</Label>
        <TextInputForm
          placeholder="숫자만 입력"
          onChange={handleAgeChange}
        />
        {ageError && (
          <p style={{ color: 'salmon', fontSize: '0.9rem', marginTop: '0.2rem' }}>
            {ageError}
          </p>
        )}

        <Label className={styles.largeLabel} color="white" fontSize="1.5rem" fontFamily="Arial" fontStyle="normal">전화번호</Label>
        <TextInputForm onChange={e => setPhone(e.target.value)} />

        <Label className={styles.largeLabel} color="white" fontSize="1.5rem" fontFamily="Arial" fontStyle="normal">Email</Label>
        <TextInputForm onChange={e => setEmail(e.target.value)} />

        <Label className={styles.largeLabel} color="white" fontSize="1.5rem" fontFamily="Arial" fontStyle="normal">집 주소</Label>
        <TextInputForm onChange={e => setAddress(e.target.value)} />
      </div>

      {/* 액션 버튼 */}
      <div style={{ display: 'flex', justifyContent: 'center', gap: '1rem' }}>
        <SubmitButton
          value="회원가입"
          onClick={handleSubmit}
          width="150px"
          height="45px"
          fontSize='1.25rem'
          className={styles.submitButton}
        />
        <MoveButton
          value="이전 화면으로"
          onClick={() => history.back()}
          width="150px"
          height="45px"
          fontSize='1.25rem'
          className={styles.submitButton}
        />
      </div>
    </div>
  );
}