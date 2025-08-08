// components/molecules/doctorSidebar.tsx
'use client';

import React, { useEffect, useState } from 'react';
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
  const { fetchVoiceData, reset } = usePatientTrainingStore();

  // PointerSensor with activationConstraint to distinguish click vs drag
  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 8 } })
  );

  // Fetch connected patients once
  useEffect(() => {
    const fetchConnections = async () => {
      try {
        const token = localStorage.getItem('access_token');
        const res = await fetch(
          `${process.env.NEXT_PUBLIC_BE_API_URL}/users/connections`,
          { headers: { Authorization: `Bearer ${token}` } }
        );
        if (!res.ok) return;
        const { connections } = await res.json();
        const approved = connections.filter((c: any) => c.connection_status === 'approved');
        const list = approved.map((c: any) => ({
          account_id: c.patient_id,
          full_name: c.patient_name,
        }));
        setPatients(list);
        if (list.length > 0) {
          const firstPatient = list[0];
          setSelectedId(firstPatient.account_id);
          onSelectPatient(firstPatient.account_id, firstPatient.full_name);
          fetchVoiceData(firstPatient.account_id);
        }
      } catch (e) {
        console.error(e);
      }
    };
    fetchConnections();
  }, [onSelectPatient, fetchVoiceData]);

  // Handle drag end: reorder list and log
  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;
    if (!over || active.id === over.id) return;
    setPatients(prev => {
      const oldIndex = prev.findIndex(p => p.account_id === (active.id as number));
      const newIndex = prev.findIndex(p => p.account_id === (over.id as number));
      const newOrder = arrayMove(prev, oldIndex, newIndex);
      console.log('변경된 환자 순서:', newOrder.map(p => p.account_id));
      
      const updatePatientOrder = async () => {
        const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL!;
        const token = localStorage.getItem('access_token');
        const patientOrder = newOrder.map(p => p.account_id);

        try {
          const response = await fetch(`${beApiUrl}/users/list-order`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              Authorization: `Bearer ${token}`,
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

  // Handle click: receive only id, find fullName and notify parent
  const handleSelect = (id: number) => {
    if (selectedId === id) return;

    reset(); // 다른 환자 선택 시 store 리셋
    setSelectedId(id);
    const patient = patients.find(p => p.account_id === id);
    if (patient) {
      onSelectPatient(id, patient.full_name);
      fetchVoiceData(id);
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
