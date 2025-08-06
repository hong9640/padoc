"use client";

import { useEffect, useState } from 'react';
import LogoutButton from '@/components/atoms/logout';

interface UserProfile {
  full_name: string;
  [key: string]: any;
}

export default function Page() {
  const [data, setData] = useState<UserProfile | null>(null);

  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL;

  useEffect(() => {
    const fetchData = async () => {
      // 1. Get access_token from localStorage
      const accessToken = localStorage.getItem('access_token');

      if (accessToken) {
        try {
          // 2. Send GET request to api
          const response = await fetch(beApiUrl + '/users/profile', {
            method: 'GET',
            headers: {
              'Content-Type': 'application/json',
              'Authorization': `Bearer ${accessToken}`,
            },
          });

          if (!response.ok) {
            throw new Error('Network response was not ok');
          }

          const result = await response.json();
          
          // 3. Store the fetched data
          setData(result);
          console.log('Fetched data:', result);

        } catch (error) {
          console.error('Failed to fetch data:', error);
          setData(null);
        }
      } else {
        console.log('Access token not found in localStorage.');
      }
    };

    fetchData();
  }, []);

  const full_name = data ? data.full_name : null;


  return (
    <div>
      {full_name} 환자의 대시보드 입니다.
      {data && (
        <pre>{JSON.stringify(data, null, 2)}</pre>
      )}
      <LogoutButton />
    </div>
  )
}