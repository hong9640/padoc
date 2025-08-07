"use client";

import { useState } from 'react';
import Label from '@/components/atoms/label';
import TextInputForm from '@/components/atoms/textInputForm';
import PasswordInputForm from '@/components/atoms/passwordInputForm';
import SubmitButton from '@/components/atoms/submitButton';
import MoveButton from '@/components/atoms/moveButton';
import CheckPassword from '@/components/atoms/checkPassword';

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
    <div style={{ padding: '2rem', maxWidth: '800px', margin: '0 auto', border: '1px solid #ddd', borderRadius: '20px', backgroundColor: 'white' }}>
      <h1 style={{ textAlign: 'center', fontSize: '1.8rem', marginBottom: '1.5rem' }}>회원가입</h1>

      <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '1.5rem' }}>
        <button onClick={() => setAccountType('patient')} style={{ padding: '0.5rem 1.5rem', backgroundColor: accountType === 'patient' ? '#1C2A53' : '#eee', color: accountType === 'patient' ? 'white' : 'black', borderTopLeftRadius: '10px', borderBottomLeftRadius: '10px', border: '1px solid #1C2A53', cursor: 'pointer' }}>일반 계정</button>
        <button onClick={() => setAccountType('doctor')} style={{ padding: '0.5rem 1.5rem', backgroundColor: accountType === 'doctor' ? '#1C2A53' : '#eee', color: accountType === 'doctor' ? 'white' : 'black', borderTopRightRadius: '10px', borderBottomRightRadius: '10px', border: '1px solid #1C2A53', cursor: 'pointer' }}>의사 계정</button>
      </div>

      <div style={{ backgroundColor: '#1C2A53', color: 'white', padding: '1rem', borderRadius: '10px', marginBottom: '1.5rem' }}>
        <Label color="white">ID</Label>
        <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
          <TextInputForm onChange={(e) => { setLoginId(e.target.value); setIsIdChecked(false); setIdCheckMessage(null); }} />
          <MoveButton value="중복확인" onClick={handleCheckDuplicateId} width="90px" height="40px" backgroundColor="#007bff" color="white" fontSize="0.9rem" />
        </div>
        {idCheckMessage && (
          <p style={{ color: isIdChecked ? 'lightgreen' : 'salmon', fontSize: '0.9rem', marginTop: '0.5rem' }}>{idCheckMessage}</p>
        )}

        <Label color="white">PWD</Label>
        <PasswordInputForm onChange={(e) => setPwd(e.target.value)} />
        <Label color="white">PWD check</Label>
        <PasswordInputForm onChange={(e) => setPwdCheck(e.target.value)} />
        <CheckPassword isMatched={isPasswordMatched} />

        <Label color="white">full name</Label>
        <TextInputForm onChange={(e) => setFullName(e.target.value)} />

        {accountType === 'doctor' && (
          <>
            <Label color="white">doctor license check</Label>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
              <TextInputForm onChange={(e) => setLicenseId(e.target.value)} />
              <button onClick={handleCheckDoctorLicense} style={{ backgroundColor: 'white', color: '#1C2A53', borderRadius: '5px', border: 'none', padding: '0.5rem 1rem', fontWeight: 'bold', cursor: 'pointer' }}>확인 요청</button>
            </div>
            {licenseCheckMessage && (
              <p style={{ color: isLicenseChecked ? 'lightgreen' : 'salmon', fontSize: '0.9rem', marginTop: '0.5rem' }}>
                {licenseCheckMessage}
              </p>
            )}
            <p style={{ color: 'red', fontSize: '0.8rem' }}>
              의료인 면허 정보를 입력하세요. <br />
              네트워크 상황에 따라 시간이 소요될 수 있습니다.
            </p>
          </>
        )}
      </div>
      <div style={{ backgroundColor: '#1C2A53', color: 'white', padding: '1rem', borderRadius: '10px', marginBottom: '2rem' }}>
        <Label color="white">선택사항</Label>
        <Label color="white">gender</Label>
        <select onChange={(e) => setGender(e.target.value as 'male' | 'female')} style={{ width: '100%', padding: '0.5rem', borderRadius: '5px', border: '1px solid #ccc', fontSize: '1rem' }}>
          <option value="male" style={{color:'black'}}>남성</option>
          <option value="female" style={{color:'black'}}>여성</option>
        </select>
        <Label color="white">age</Label>
        <TextInputForm
          placeholder="숫자만 입력해주세요"
          onChange={handleAgeChange}
        />
        {ageError && (
          <p style={{ color: 'salmon', fontSize: '0.9rem', marginTop: '0.2rem' }}>
            {ageError}
          </p>
        )}

        <Label color="white">phone</Label>
        <TextInputForm onChange={(e) => setPhone(e.target.value)} />
        <Label color="white">email</Label>
        <TextInputForm onChange={(e) => setEmail(e.target.value)} />
        <Label color="white">address</Label>
        <TextInputForm onChange={(e) => setAddress(e.target.value)} />
      </div>

      <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '1rem' }}>
        <SubmitButton
          value="회원가입"
          width="120px"
          height="45px"
          onClick={handleSubmit}
        />
      </div>

      <div style={{ display: 'flex', justifyContent: 'center' }}>
        <MoveButton value="이전 화면으로" onClick={() => history.back()} width="150px" />
      </div>
    </div>
  );
}
