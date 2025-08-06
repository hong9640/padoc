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
import axios from "axios";

interface Patient {
  id: number;
  fullName: string;
}

const DoctorSidebar = () => {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);

  const sensors = useSensors(useSensor(PointerSensor));

  // ✅ 연결된 환자 리스트 API 호출
  useEffect(() => {
    const fetchConnections = async () => {
      try {
        const token = localStorage.getItem("access_token");
        const response = await axios.get(
          "http://i13a106.p.ssafy.io:8000/users/connections",
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        const connected = response.data.connections.filter(
          (conn: any) => conn.connection_status === "connected"
        );

        const patientList = connected.map((conn: any) => ({
          id: conn.patient_id,
          fullName: conn.patient_name,
        }));

        setPatients(patientList);
        if (patientList.length > 0) setSelectedId(patientList[0].id);
      } catch (error) {
        console.error("Error fetching patients:", error);
      }
    };

    fetchConnections();
  }, []);

  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;
    if (active.id !== over?.id) {
      const oldIndex = patients.findIndex((p) => p.id === active.id);
      const newIndex = patients.findIndex((p) => p.id === over?.id);
      const newOrder = arrayMove(patients, oldIndex, newIndex);
      setPatients(newOrder);
      console.log("변경된 환자 순서:", newOrder.map((p) => p.fullName));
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
      {patients.length === 0 ? (
        <div style={{ color: "gray" }}>연결된 환자가 없습니다.</div>
      ) : (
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
      )}
    </div>
  );
};

export default DoctorSidebar;
