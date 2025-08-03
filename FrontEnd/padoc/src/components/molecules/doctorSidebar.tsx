"use client";

import React, { useState, useEffect } from "react";
import {
  DndContext,
  closestCenter,
  useSensor,
  useSensors,
  PointerSensor,
  DragEndEvent,
} from "@dnd-kit/core";
import {
  SortableContext,
  verticalListSortingStrategy,
  arrayMove,
} from "@dnd-kit/sortable";
import SortablePatientButton from "@/components/molecules/sortablePatientButton";

interface Patient {
  id: number;
  fullName: string;
}

const DoctorSidebar = () => {
  const [patients, setPatients] = useState<Patient[]>([
    { id: 1, fullName: "DummyPatient" },
    { id: 2, fullName: "VeryLongPatientNameThatShouldBeCut" },
    { id: 3, fullName: "AnotherDummyPatient" },
    { id: 4, fullName: "FourthPatientWithLongNameToo" },
  ]);
  const [selectedId, setSelectedId] = useState<number>(1);

  const sensors = useSensors(useSensor(PointerSensor));

  // ✅ 초기 로딩 시 환자 순서를 출력
  useEffect(() => {
    console.log("초기 환자 순서:", patients.map(p => p.fullName));
  }, []);

  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;
    if (active.id !== over?.id) {
      const oldIndex = patients.findIndex((p) => p.id === active.id);
      const newIndex = patients.findIndex((p) => p.id === over?.id);
      const newOrder = arrayMove(patients, oldIndex, newIndex);
      setPatients(newOrder);

      // ✅ 순서 변경 후 콘솔 출력
      console.log("변경된 환자 순서:", newOrder.map(p => p.fullName));
    }
  };

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        gap: "8px",
        width: "180px",
        padding: "1rem",
        backgroundColor: "#f0f0f0",
      }}
    >
      <DndContext
        sensors={sensors}
        collisionDetection={closestCenter}
        onDragEnd={handleDragEnd}
      >
        <SortableContext
          items={patients.map((p) => p.id)}
          strategy={verticalListSortingStrategy}
        >
          {patients.map((p) => (
            <SortablePatientButton
              key={p.id}
              id={p.id}
              fullName={p.fullName}
              isActive={p.id === selectedId}
              onClick={setSelectedId}
            />
          ))}
        </SortableContext>
      </DndContext>
    </div>
  );
};

export default DoctorSidebar;
