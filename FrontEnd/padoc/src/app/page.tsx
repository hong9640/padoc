"use client";
import Logo from "@/components/atoms/logo"
import Container from "@/components/atoms/container";
import Text from "@/components/atoms/text";
import Label from "@/components/atoms/label";
import TextInputForm from "@/components/atoms/textInputForm";
import PasswordInputForm from "@/components/atoms/passwordInputForm";
import SubmitButton from "@/components/atoms/submitButton";
import MoveButton from "@/components/atoms/moveButton";
import CheckPassword from "@/components/atoms/checkPassword";
import RadioButton from "@/components/atoms/radioButton";
import RecordButton from "@/components/atoms/recordButton";
import WaveformVisualizer from "@/components/atoms/waveformVisualizer";
import FileUpload from "@/components/atoms/fileUpload";
import CheckSending from "@/components/atoms/checkSending";
import RadarChart from "@/components/atoms/radarChart";
import CalendarPage from "@/components/molecules/calenderMolecule";
import PatientGraphMolecule from "@/components/molecules/patientGraphMolecule";
import DoctorGraphMolecule from "@/components/molecules/doctorGraphMolecule";
import AudioWaveformController from "@/components/molecules/audioWaveformController";
import PatientVoiceTrainingTable from "@/components/molecules/patientVoiceTrainingTable";
import PatientSearchBar from "@/components/atoms/patientSearchBar";
import ConnectedDoctorList from "@/components/organisms/connectedDoctorList";

export default function Home() {
  // 예시용 더미 데이터
  const voiceDataArray = [
    {
      voice_id: 1,
      patient_id: 101,
      file_path: "/voices/patient101/voice_a_20240517.wav",
      created_at: "2024-05-17T14:30:00Z",
      a_features: {
        jitter: { local: 0.4 },
        shimmer: { local: 0.5 },
        hnr: 12.3,
        nhr: 0.1,
        f0: 110,
        max_f0: 120,
        min_f0: 100,
      },
      sentence_features: {
        cpp: 18.2,
        csid: 3.4,
      },
    },
    {
      voice_id: 2,
      patient_id: 101,
      file_path: "/voices/patient101/voice_a_20240519.wav",
      created_at: "2024-05-19T10:20:00Z",
      a_features: {
        jitter: { local: 0.3 },
        shimmer: { local: 0.4 },
        hnr: 13.1,
        nhr: 0.15,
        f0: 120,
        max_f0: 130,
        min_f0: 110,
      },
      sentence_features: {
        cpp: 19.1,
        csid: 2.8,
      },
    },
    {
      voice_id: 3,
      patient_id: 101,
      file_path: "/voices/patient101/voice_a_20240521.wav",
      created_at: "2024-05-21T09:15:00Z",
      a_features: {
        jitter: { local: 0.5 },
        shimmer: { local: 0.6 },
        hnr: 11.5,
        nhr: 0.2,
        f0: 100,
        max_f0: 115,
        min_f0: 95,
      },
      sentence_features: {
        cpp: 17.6,
        csid: 4.2,
      },
    },
  ];
  return (
    <div style={{ backgroundColor: "white" }}>
      <Logo />
      <Container height="300px" width="300px" backgroundColor="lightgray">
        <p>여긴 컨테이너 내부이다</p>
      </Container>
      <Text color="black" textAlign="center">this is text component</Text>
      <Text color="gray">this is another text component</Text>
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
        <Label htmlFor="labeltest" color="black">this is label component</Label>
        <TextInputForm id="labeltest" />
        <Label htmlFor="passwordtest" color="black">this is password label</Label>
        <PasswordInputForm id="passwordtest" />
        <SubmitButton value="제출 컴포넌트" border="black solid 1px" borderRadius="4px" backgroundColor="gray" color="black" />
      </div>
      <MoveButton value="이동 컴포넌트" border="black solid 1px" borderRadius="4px" backgroundColor="gray" color="white" />
      <div>
        <CheckPassword />
        <CheckPassword isMatched={true} />
        <CheckPassword isMatched={false} />
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', cursor: 'pointer' }}>
        <RadioButton id="one" name="test-group" label="라디오 테스트 1" height="150px" width="150px" selectedColor="green" />
        <RadioButton id="two" name="test-group" label="라디오 테스트 2" height="150px" width="150px" selectedColor="cyan" />
      </div>
      <RecordButton />
      <div>
        <WaveformVisualizer isRecording={false} />
        <WaveformVisualizer isRecording={false} />
      </div>
      <FileUpload apiUrl="" />
      <div>
        <CheckSending sendingStatus="" />
        <CheckSending sendingStatus="sending" />
        <CheckSending sendingStatus="done" />
      </div>
      <div>
        <RadarChart
          data1={{
            date: '2025-08-01',
            jitter: 0.007,
            shimmer: 0.07,
            NHR: 0.0045,
            f0: 200,
            max_f0: 250,
            min_f0: 150,
          }}
        />

        <RadarChart
          data1={{
            date: '2025-08-01',
            jitter: 0.007,
            shimmer: 0.07,
            NHR: 0.0045,
            f0: 200,
            max_f0: 250,
            min_f0: 150,
          }}
          data2={{
            date: '2025-07-15',
            jitter: 0.0069,
            shimmer: 0.069,
            NHR: 0.0040,
            f0: 200,
            max_f0: 255,
            min_f0: 160,
          }}
        />
      </div>
      <CalendarPage />
      <Container height="auto" width="400px">
        <PatientGraphMolecule />
      </Container>
      <Container height="auto" width="400px">
        <DoctorGraphMolecule />
      </Container>
      <AudioWaveformController src="/img/normal.wav" />
      <div style={{ padding: "2rem" }}>
        <h2 style={{ color: "white" }}>환자 음성 훈련 기록 테이블</h2>
        <PatientVoiceTrainingTable data={voiceDataArray} />
      </div>
      <PatientSearchBar
        onSearch={(query) => alert(`검색어: ${query}`)}
        placeholder="환자 이름을 검색하세요" />
      <Container>
        <ConnectedDoctorList />
      </Container>
    </div>
  );
}
