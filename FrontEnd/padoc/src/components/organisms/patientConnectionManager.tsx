'use client';

import React, { useEffect, useState } from "react";
import UnconnectedPatientItem from "@/components/molecules/unconnectedPatientItem";
import PendingRequestPatientItem from "@/components/molecules/pendingRequestPatientItem";
import ConnectedPatientItem from "@/components/molecules/connectedPatientItem";
import PatientSearchBar from "@/components/atoms/patientSearchBar";
import useUserStore from "@/store/userStore";

interface Connection {
  id: number;
  doctor_id: number;
  doctor_name: string;
  patient_id: number;
  patient_name: string;
  connection_status: 'pending' | 'connected';
}

const PatientConnectionManager = () => {
  const [connections, setConnections] = useState<Connection[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const { userData } = useUserStore();
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL;

  const accessToken = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null;

  const fetchConnections = async () => {
    try {
      const res = await fetch(`${beApiUrl}/users/connections`, {
        method: 'GET',
        headers: {
          Authorization: `Bearer ${accessToken}`,
          'Content-Type': 'application/json',
        },
      });
      const data = await res.json();
      setConnections(data.connections || []);
    } catch (err) {
      console.error("연결 목록 조회 실패", err);
    }
  };

  const handleSearch = async (query: string) => {
    setSearchQuery(query);
    try {
      const res = await fetch(`${beApiUrl}/users/search?query=${query}`, {
        headers: {
          Authorization: `Bearer ${accessToken}`,
        },
      });
      const data = await res.json();

      const existingPatientIds = connections.map((c) => c.patient_id);
      const newResults = data.results.filter((user: any) => !existingPatientIds.includes(user.account_id));

      const unconnectedResults: Connection[] = newResults.map((user: any) => ({
        id: -1,
        doctor_id: userData?.account_id,
        doctor_name: userData?.full_name,
        patient_id: user.account_id,
        patient_name: user.full_name,
        connection_status: 'unconnected',
      }));

      setConnections((prev) => [...prev, ...unconnectedResults]);
    } catch (err) {
      console.error("환자 검색 실패", err);
    }
  };

  const handleConnect = async (patient_id: number) => {
    try {
      await fetch(`${beApiUrl}/users/connections/requests`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${accessToken}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ patient_id }),
      });
      fetchConnections();
    } catch (err) {
      console.error("연결 요청 실패", err);
    }
  };

  const handleDisconnect = async (connection_id: number) => {
    try {
      await fetch(`${beApiUrl}/users/connections/${connection_id}`, {
        method: 'DELETE',
        headers: {
          Authorization: `Bearer ${accessToken}`,
        },
      });
      fetchConnections();
    } catch (err) {
      console.error("연결 해제 실패", err);
    }
  };

  useEffect(() => {
    fetchConnections();
  }, []);

  const unconnectedPatients = connections.filter((c) => c.connection_status === 'unconnected');
  const pendingPatients = connections.filter((c) => c.connection_status === 'pending');
  const connectedPatients = connections.filter((c) => c.connection_status === 'connected');

  return (
    <div style={{ padding: "1rem" }}>
      <PatientSearchBar onSearch={handleSearch} />

      <h3>🔍 연결되지 않은 환자</h3>
      {unconnectedPatients.map((patient) => (
        <UnconnectedPatientItem
          key={patient.patient_id}
          patientName={patient.patient_name}
          onConnect={() => handleConnect(patient.patient_id)}
        />
      ))}

      <h3>📨 요청 중인 환자</h3>
      {pendingPatients.map((patient) => (
        <PendingRequestPatientItem
          key={patient.id}
          patientName={patient.patient_name}
          onCancelRequest={() => handleDisconnect(patient.id)}
        />
      ))}

      <h3>✅ 연결된 환자</h3>
      {connectedPatients.map((patient) => (
        <ConnectedPatientItem
          key={patient.id}
          patientName={patient.patient_name}
          onDisconnect={() => handleDisconnect(patient.id)}
        />
      ))}
    </div>
  );
};

export default PatientConnectionManager;
