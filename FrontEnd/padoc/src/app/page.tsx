import Logo from "@/components/atoms/logo"
import Container from "@/components/atoms/container";
import Text from "@/components/atoms/text";
import Label from "@/components/atoms/label";
import TextInputForm from "@/components/atoms/textInputForm";
import PasswordInputForm from "@/components/atoms/passwordInputForm";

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
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
        <Label htmlFor="passwordtest" color="white">this is password label</Label>
        <PasswordInputForm id="passwordtest" />
      </div>
    </div>
  );
}
