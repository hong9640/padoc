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
import PlayButton from "@/components/atoms/playButton";
import AudioWaveformPlayer from "@/components/atoms/audioWaveformPlayer";
import AudioWaveformController from "@/components/molecules/audioWaveformController";

export default function Home() {
  return (
    <div style={{ backgroundColor: "#113172" }}>
      <Logo />
      <Container height="300px" width="300px" backgroundColor="lightgray">
        <p>여긴 컨테이너 내부이다</p>
      </Container>
      <Text color="white" textAlign="center">this is text component</Text>
      <Text color="gray">this is another text component</Text>
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
        <Label htmlFor="labeltest" color="white">this is label component</Label>
        <TextInputForm id="labeltest" />
        <Label htmlFor="passwordtest" color="white">this is password label</Label>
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
        <WaveformVisualizer isRecording={true}/>
        <WaveformVisualizer isRecording={false}/>
      </div>
      <Container backgroundColor="gray">
        <FileUpload />
      </Container>
      <AudioWaveformController src="/img/normal.wav" />
    </div>
  );
}
