// components/molecules/doctorSidebar.tsx
'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import {
  DndContext,
  closestCenter,
  useSensor,
  useSensors,
  PointerSensor,
  DragEndEvent,
} from '@dnd-kit/core';
import {
  SortableContext,
  verticalListSortingStrategy,
  arrayMove,
} from '@dnd-kit/sortable';
import SortablePatientButton from './sortablePatientButton';

import usePatientTrainingStore from '@/store/patientTrainingInformationStore';
import useSelectedPatientStore from '@/store/selectedPatientStore';

interface Patient {
  account_id: number;
  full_name: string;
}

interface DoctorSidebarProps {
  onSelectPatient: (id: number | null, fullName: string) => void;
}

export default function DoctorSidebar({ onSelectPatient }: DoctorSidebarProps) {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const router = useRouter();
  const { selectedPatient } = useSelectedPatientStore();
  const { fetchVoiceData } = usePatientTrainingStore();

  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 8 } })
  );

  // localStorage에서 토큰 가져오기
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const token = localStorage.getItem('access_token');
      setAccessToken(token);
    }
  }, []);

  useEffect(() => {
    const fetchAndSortPatients = async () => {
      if (!accessToken) {
        router.push('/');
        return;
      }
      try {
        const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL!;

        const [connectionsRes, orderRes] = await Promise.all([
          fetch(`${beApiUrl}/users/connections`, { headers: { Authorization: `Bearer ${accessToken}` } }),
          fetch(`${beApiUrl}/users/list-order`, { headers: { Authorization: `Bearer ${accessToken}` } })
        ]);

        if (!connectionsRes.ok || !orderRes.ok) return;

        const { connections } = await connectionsRes.json();
        const { patient_order: patientOrder } = await orderRes.json();

        const approved: Patient[] = connections
          .filter((c: any) => c.connection_status === 'approved')
          .map((c: any) => ({ account_id: c.patient_id, full_name: c.patient_name }));

        const sortedList = approved.sort((a: Patient, b: Patient) => {
          const aIndex = patientOrder.indexOf(a.account_id);
          const bIndex = patientOrder.indexOf(b.account_id);
          if (aIndex === -1 && bIndex === -1) return 0;
          if (aIndex === -1) return 1;
          if (bIndex === -1) return -1;
          return aIndex - bIndex;
        });

        setPatients(sortedList);

        if (sortedList.length > 0 && !selectedPatient) {
          const patientToSelect = sortedList[0];
          setSelectedId(patientToSelect.account_id);
          onSelectPatient(patientToSelect.account_id, patientToSelect.full_name);
          fetchVoiceData(patientToSelect.account_id, accessToken);
        } else if (selectedPatient) {
          setSelectedId(selectedPatient.account_id);
          fetchVoiceData(selectedPatient.account_id, accessToken);
        }
      } catch (e) {
        console.error(e);
      }
    };

    fetchAndSortPatients();
  }, [onSelectPatient, fetchVoiceData, selectedPatient, router, accessToken]);

  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;
    if (!over || active.id === over.id) return;
    setPatients(prev => {
      const oldIndex = prev.findIndex(p => p.account_id === (active.id as number));
      const newIndex = prev.findIndex(p => p.account_id === (over.id as number));
      const newOrder = arrayMove(prev, oldIndex, newIndex);
      
      const updatePatientOrder = async () => {
        if (!accessToken) {
          router.push('/');
          return;
        }
        const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL!;
        const patientOrder = newOrder.map(p => p.account_id);

        try {
          const response = await fetch(`${beApiUrl}/users/list-order`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              Authorization: `Bearer ${accessToken}`,
            },
            body: JSON.stringify({ patient_order: patientOrder }),
          });

          if (!response.ok) {
            throw new Error('환자 순서 변경에 실패했습니다.');
          }

          console.log('환자 순서가 성공적으로 업데이트되었습니다.');
        } catch (error) {
          console.error('환자 순서 변경 요청 실패:', error);
          setPatients(prev);
        }
      };

      updatePatientOrder();

      return newOrder;
    });
  };

  const handleSelect = (id: number) => {
    if (selectedId === id) return;

    // reset(); // This line was removed as per the edit hint
    setSelectedId(id);
    const patient = patients.find(p => p.account_id === id);
    if (patient && accessToken) {
      onSelectPatient(id, patient.full_name);
      fetchVoiceData(id, accessToken);
    }
  };

  return (
    <aside style={{ width: 200, padding: 16, background: '#f0f0f0' }}>
      <h2>연결된 환자</h2>
      <DndContext sensors={sensors} collisionDetection={closestCenter} onDragEnd={handleDragEnd}>
        <SortableContext items={patients.map(p => p.account_id)} strategy={verticalListSortingStrategy}>
          {patients.map(p => (
            <SortablePatientButton
              key={p.account_id}
              id={p.account_id}
              fullName={p.full_name}
              isActive={p.account_id === selectedId}
              onClick={handleSelect}
            />
          ))}
        </SortableContext>
      </DndContext>
      {patients.length === 0 && <p>연결된 환자가 없습니다.</p>}
    </aside>
  );
}