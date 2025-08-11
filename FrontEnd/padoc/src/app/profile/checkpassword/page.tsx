'use client'

import { useState } from "react"
import Label from "@/components/atoms/label"
import PasswordInputForm from "@/components/atoms/passwordInputForm"
import SubmitButton from "@/components/atoms/submitButton"
import MoveButton from "@/components/atoms/moveButton"
import Link from "next/link"
import { useRouter } from "next/navigation"

export default function Page() {
  const router = useRouter()
  const [pwd, setPwd] = useState('');
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL;

  let nextRoute = '/'
  let beforeRoute = '/'

  const accessToken = localStorage.getItem('access_token');

  const role = localStorage.getItem('role')
  
  if (role === 'patient') {
    nextRoute = '/patient/profile/modify'
    beforeRoute = '/patient/profile'
  } else if (role === 'doctor') {
    nextRoute = '/doctor/profile/modify'
    beforeRoute = '/doctor/profile'
  } else {
    nextRoute = '/'
  }

  const handleSuccess = () => {
    alert('비밀번호 확인이 완료되었습니다.');
    router.push(nextRoute);
  };

  const handleError = () => {
    alert('비밀번호가 일치하지 않습니다.');
  };

  const handleSubmit = async () => {
    const payload: Record<string, any> = {
      "password": pwd,
    };
    try {
      console.log(payload)
      const response = await fetch(beApiUrl + '/auth/verify-password', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const errText = await response.text();
        throw new Error(errText || '비밀번호 확인에 실패하였습니다.');
      }

      const data = await response.json();

      if (data.result === true) {
        handleSuccess();
      } else {
        handleError();
      }
      
    } catch (err) {
      handleError();
    }
  };

  return (
    <div>
      <Label color="white">PWD</Label>
      <PasswordInputForm onChange={(e) => setPwd(e.target.value)} />
      <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '1rem', padding: '1rem' }}>
        <SubmitButton
          value="비밀번호 확인"
          width="120px"
          height="auto"
          onClick={handleSubmit}
        />
        <Link href={beforeRoute}><MoveButton value="이전 페이지로 이동" width="auto" /></Link>
      </div>
    </div>
  )
}