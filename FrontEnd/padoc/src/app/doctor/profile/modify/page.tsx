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
      
      console.log('의사 프로필 수정 페이지 로드:', { token: !!token, role });
      
      setAccessToken(token);
      
      // 토큰이 없거나 의사가 아닌 경우 홈으로 리다이렉션
      if (!token) {
        console.log('토큰이 없음 - 홈으로 리다이렉션');
        router.push('/');
        return;
      }
      
      if (role !== 'doctor') {
        console.log('의사가 아님 - 홈으로 리다이렉션');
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
    window.location.href = '/doctor/profile';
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
    <div>
      <h1>의사계정 프로필 수정 페이지</h1>
      <LogoutButton />
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>

        <div style={{ padding: '2rem', maxWidth: '800px', margin: '0 auto', border: '1px solid var(--border-light)', borderRadius: '20px', backgroundColor: 'var(--white)' }}>
          <h1 style={{ textAlign: 'center', fontSize: '1.8rem', marginBottom: '1.5rem' }}>프로필 수정</h1>

          <div style={{ backgroundColor: 'var(--dark-blue)', color: 'var(--white)', padding: '1rem', borderRadius: '10px', marginBottom: '1.5rem' }}>
            <Label color="white">ID</Label>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
              <span style={{
                display: 'inline-block',
                height: 'auto',
                width: '100%',
                color: 'black',
                textAlign: 'start',
                fontSize: '1rem',
                fontFamily: 'Arial',
                fontStyle: 'normal',
                backgroundColor: 'lightgray',
                border: '1px solid var(--gray-medium)',
                borderRadius: '4px',
                padding: '4px 8px',
                cursor: 'not-allowed'
              }}>{loginId}</span>
            </div>
            <Label color="white">full name</Label>
            <TextInputForm value={fullName} onChange={(e) => setFullName(e.target.value)} />
          </div>

          <div style={{ backgroundColor: 'var(--dark-blue)', color: 'var(--white)', padding: '1rem', borderRadius: '10px', marginBottom: '2rem' }}>
            <Label color="white">선택사항</Label>

            <Label color="white">email</Label>
            <TextInputForm value={email?email:''} onChange={(e) => setEmail(e.target.value)} />
            <Label color="white">phone</Label>
            <TextInputForm value={phone?phone:''} onChange={(e) => setPhone(e.target.value)} />
            <Label color="white">address</Label>
            <TextInputForm value={address?address:''} onChange={(e) => setAddress(e.target.value)} />

            <Label color="white">gender</Label>
            <select value={gender || ''} onChange={(e) => setGender(e.target.value as 'male' | 'female')} style={{ width: '100%', padding: '0.5rem', borderRadius: '5px', border: '1px solid var(--gray-medium)', fontSize: '1rem' }}>
              <option value="male" style={{ color: 'black' }}>남성</option>
              <option value="female" style={{ color: 'black' }}>여성</option>
            </select>

            <Label color="white">age</Label>
            <TextInputForm
              value={age === null ? '' : String(age)}
              placeholder="숫자만 입력해주세요"
              onChange={handleAgeChange}
            />
            {ageError && (
              <p style={{ color: 'salmon', fontSize: '0.9rem', marginTop: '0.2rem' }}>
                {ageError}
              </p>
            )}

          </div>

          <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '1rem' }}>
            <SubmitButton
              value="프로필 수정"
              width="120px"
              height="45px"
              onClick={handleSubmit}
            />
          </div>

          <div style={{ display: 'flex', justifyContent: 'center' }}>
            <Link href={'/doctor/profile'}><MoveButton value="이전 페이지로 이동" width="auto" /></Link>
          </div>
        </div>
      </div>
    </div>
  )
}