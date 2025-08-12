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
import SubmitButton from '@/components/atoms/submitButton';
import useAuthStore from '@/store/authStore';
import { authenticatedGet, authenticatedPost } from '@/utils/api';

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
  const { accessToken, isAuthenticated } = useAuthStore();
  const router = useRouter();
  const { selectedPatient } = useSelectedPatientStore();

  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 8 } })
  );

  const handleRequestConnection = async () => {
    await router.push('/doctor/connection');
  };


  useEffect(() => {
    const fetchAndSortPatients = async () => {
      if (!isAuthenticated) {
        return;
      }
      try {
        const [connectionsRes, orderRes] = await Promise.all([
          authenticatedGet('/users/connections'),
          authenticatedGet('/users/list-order')
        ]);

        if (connectionsRes.error || orderRes.error) {
          return;
        }

        const { connections } = connectionsRes.data;
        const { patient_order: patientOrder } = orderRes.data;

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
        } else if (selectedPatient) {
          setSelectedId(selectedPatient.account_id);
        }
      } catch (e) {
        // 에러 처리
      }
    };

    fetchAndSortPatients();
  }, [onSelectPatient, selectedPatient, isAuthenticated]);

  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;
    if (!over || active.id === over.id) return;
    setPatients(prev => {
      const oldIndex = prev.findIndex(p => p.account_id === (active.id as number));
      const newIndex = prev.findIndex(p => p.account_id === (over.id as number));
      const newOrder = arrayMove(prev, oldIndex, newIndex);
      
      const updatePatientOrder = async () => {
        if (!isAuthenticated) {
          return;
        }
        const patientOrder = newOrder.map(p => p.account_id);

        try {
          const { error } = await authenticatedPost('/users/list-order', { patient_order: patientOrder });
          if (error) {
            throw new Error('환자 순서 변경에 실패했습니다.');
          }
        } catch (error) {
          setPatients(prev);
        }
      };

      updatePatientOrder();

      return newOrder;
    });
  };

  const handleSelect = (id: number) => {
    if (selectedId === id) return;

    setSelectedId(id);
    const patient = patients.find(p => p.account_id === id);
    if (patient && isAuthenticated) {
      onSelectPatient(id, patient.full_name);
    }
  };

  return (
    <aside style={{ width: 200, padding: 16, background: 'var(--gray-bg)', display: 'flex', flexDirection: 'column', height: '100%' }}>
      <h2>연결된 환자</h2>
      <div style={{ flex: 1, overflowY: 'auto' }}>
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
      </div>
      
      <div style={{ marginTop: 'auto', paddingTop: '1rem' }}>
        <SubmitButton
          value='환자 연결 신청'
          onClick={handleRequestConnection}
          height='40px'
          width='100%'
          backgroundColor='var(--brand-blue)'
          color='white'
          fontSize='1rem'
          borderRadius='8px'
          border='none'
        />
      </div>
    </aside>
  );
}