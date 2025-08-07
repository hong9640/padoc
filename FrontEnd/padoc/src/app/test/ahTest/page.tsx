'use client'

import Link from "next/link"
import MoveButton from "@/components/atoms/moveButton"
import TestRecord from "@/components/molecules/testRecord"
import Text from "@/components/atoms/text"
import Container from "@/components/atoms/container"
import FileUpload from "@/components/atoms/fileUpload"

export default function Page() {
  const beApiUrl = process.env.NEXT_PUBLIC_BE_API_URL + "/screening";

  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      justifyContent: 'center',
      textAlign: 'center',
    }}>
      <Text>1번 음성 테스트 <br />녹음 버튼을 누르고 <br /> 5초간 "아" 소리를 내주세요.</Text>
      <Container backgroundColor="beige" borderRadius="30px" width="100%" padding="20px">
        <TestRecord testtype="voice_ah" />
        <div>
          <Text>또는 파일 업로드</Text>
          <FileUpload apiUrl={beApiUrl} recording_type="voice_ah" />
        </div>
      </Container>
      <div style={{ textAlign: "center", marginTop: "20px" }}>
        <Link href={"/"}><MoveButton value="초기 화면으로" width="auto" margin='10px' /></Link>
      </div>
    </div>
  )
}