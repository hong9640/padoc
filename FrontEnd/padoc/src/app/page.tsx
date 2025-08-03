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

export default function Home() {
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
    </div>
  );
}
