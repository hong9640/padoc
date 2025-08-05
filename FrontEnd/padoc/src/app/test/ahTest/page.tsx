import Link from "next/link"
import MoveButton from "@/components/atoms/moveButton"
import TestRecord from "@/components/molecules/testRecord"
import Text from "@/components/atoms/text"
import Container from "@/components/atoms/container"
import FileUpload from "@/components/atoms/fileUpload"

export default function Page() {
  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      justifyContent: 'center',
      textAlign: 'center',
    }}>
      <Text>1번 음성 테스트 <br />녹음 버튼을 누르고 <br /> 5초간 "아" 소리를 내주세요.</Text>
      <Container backgroundColor="beige" borderRadius="30px" width="100%" padding="20px">
        <TestRecord testtype="ah" />
<<<<<<< HEAD
        <Link href={"/test/sentencetest"}><MoveButton value="제출하기" width="auto" margin='10px' /></Link>
=======
>>>>>>> 749c7988ccff3e6ea621948ed4bb9b0dd3131189
        <div>
          <Text>또는 파일 업로드</Text>
          <FileUpload apiUrl="#test" />
        </div>
      </Container>
      <div style={{ textAlign: "center", marginTop: "20px" }}>
        <Link href={"/"}><MoveButton value="초기 화면으로" width="auto" margin='10px' /></Link>
      </div>
    </div>
  )
}