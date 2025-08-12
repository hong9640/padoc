'use client'

import { useEffect, useState } from "react"
import { useRouter } from 'next/navigation';
import useUserStore from "@/store/userStore"
import SubmitButton from "@/components/atoms/submitButton"
import MoveButton from "@/components/atoms/moveButton"
import Link from "next/link"
import LogoutButton from "@/components/atoms/logout"
import Label from '@/components/atoms/label';
import TextInputForm from '@/components/atoms/textInputForm';

import styles from './patientProfileEdit.module.css';

interface UserData {
  login_id: string;
  full_name: string;
  email: string | null;
  phone_number: string | null;
  address: string | null;
  gender: string | null;
  age: number | null;
  // [key: string]: any; // 그 외 다른 속성들도 포함할 수 있도록
}

export default function Page() {
  const router = useRouter();
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL;
  
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const { userData, setUser } = useUserStore();
  const [loginId, setLoginId] = useState('');
  const [fullName, setFullName] = useState('');
  const [phone, setPhone] = useState<string | null>(null);
  const [email, setEmail] = useState<string | null>(null);
  const [address, setAddress] = useState<string | null>(null);
  const [gender, setGender] = useState<string | null>(null);
  const [age, setAge] = useState<number | null>(null);
  const [ageError, setAgeError] = useState<string | null>(null);

  // localStorage에서 토큰 가져오기
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const token = localStorage.getItem('access_token');
      const role = localStorage.getItem('role');
      
      console.log('환자 프로필 수정 페이지 로드:', { token: !!token, role });
      
      setAccessToken(token);
      
      // 토큰이 없거나 환자가 아닌 경우 홈으로 리다이렉션
      if (!token) {
        console.log('토큰이 없음 - 홈으로 리다이렉션');
        router.push('/');
        return;
      }
      
      if (role !== 'patient') {
        console.log('환자가 아님 - 홈으로 리다이렉션');
        router.push('/');
        return;
      }
    }
  }, []); // router 의존성 제거

  // 사용자 데이터 설정
  useEffect(() => {
    if (userData) {
      setLoginId(userData.login_id);
      setFullName(userData.full_name);
      setPhone(userData.phone_number);
      setEmail(userData.email);
      setAddress(userData.address);
      setGender(userData.gender);
      setAge(userData.age);
    }
  }, [userData]);

  const handleSuccess = (updatedData: UserData) => {
    setUser(updatedData);
    alert('프로필 수정에 성공했습니다.');
    window.location.href = '/patient/profile';
  };

  const handleError = () => {
    alert('프로필 수정에 실패했습니다.');
  };

  const handleSubmit = async () => {
    const payload: Record<string, any> = {
      login_id: loginId,
      full_name: fullName,
      email,
      phone_number: phone,
      address,
      gender,
      age,
    };
    try {
      const response = await fetch(beApiUrl + '/users/profile', {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${accessToken}`,
        },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const errText = await response.text();
        throw new Error(errText || '프로필 수정 실패');
      }
      const updatedUser: UserData = {
        login_id: loginId,
        full_name: fullName,
        email,
        phone_number: phone,
        address,
        gender,
        age,
      }
      handleSuccess(updatedUser);
    } catch (err) {
      handleError();
    }
  };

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
    <main className={styles.page}>
      {/* ✅ surface(흰 테두리) 내부 우측 상단 고정 */}
      <div className={styles.globalLogout}>
        <LogoutButton />
      </div>

      {/* 타이틀 */}
      <header className={styles.headerBar}>
        <h1 className={styles.title}>환자계정 프로필 수정 페이지</h1>
      </header>

      {/* 메인 카드 */}
      <section className={styles.formWrap}>
        <div className={styles.card}>
          {/* 기본 정보 */}
          <h2 className={styles.sectionTitle} >기본 정보</h2>
          <div className={styles.panel}>
            <div className={styles.field}>
              <Label color="white" fontSize="1.5rem">ID</Label>
              <span className={styles.readonly}>{loginId}</span>
            </div>

            <div className={styles.field}>
              <Label color="white" fontSize="1.5rem">이름</Label>
              <TextInputForm value={fullName} onChange={(e) => setFullName(e.target.value)} />
            </div>
          </div>

          {/* 선택 정보 */}
          <h2 className={styles.sectionTitle}>선택 정보</h2>
          <div className={styles.panel}>
            <div className={styles.field}>
              <Label color="white" fontSize="1.5rem">이메일</Label>
              <TextInputForm value={email ? email : ''} onChange={(e) => setEmail(e.target.value)} />
            </div>

            <div className={styles.field}>
              <Label color="white" fontSize="1.5rem">전화번호</Label>
              <TextInputForm value={phone ? phone : ''} onChange={(e) => setPhone(e.target.value)} />
            </div>

            <div className={styles.field}>
              <Label color="white" fontSize="1.5rem">주소</Label>
              <TextInputForm value={address ? address : ''} onChange={(e) => setAddress(e.target.value)} />
            </div>

            <div className={styles.field}>
              <Label color="white" fontSize="1.5rem">성별</Label>
              <select
                value={gender || ''}
                onChange={(e) => setGender(e.target.value as 'male' | 'female')}
                className={styles.select}
              >
                <option value="male" >남성</option>
                <option value="female">여성</option>
              </select>
            </div>

            <div className={styles.field}>
              <Label color="white" fontSize="1.5rem">나이</Label>
              <TextInputForm
                value={age === null ? '' : String(age)}
                placeholder="숫자만 입력해주세요"
                onChange={handleAgeChange}
              />
              {ageError && <p className={styles.errorMsg}>{ageError}</p>}
            </div>
          </div>

          {/* 액션 */}
          <div className={styles.actions}>
            <SubmitButton value="프로필 수정" width="140px" height="48px" onClick={handleSubmit} fontSize="1.5rem" />
            <Link href="/patient/profile" style={{ textDecoration: 'none' }}>
              <MoveButton value="이전 페이지로 이동" width="auto" height="48px" fontSize="1.5rem" />
            </Link>
          </div>
        </div>
      </section>
    </main>
  );
}