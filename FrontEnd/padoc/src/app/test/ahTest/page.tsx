import Link from "next/link"
import MoveButton from "@/components/atoms/moveButton"
import TestRecord from "@/components/molecules/testRecord"
import Text from "@/components/atoms/text"

export default function Page() {
  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      justifyContent: 'center',
      alignItems: 'center',
      textAlign: "center"
    }}>
      <Text>1번 음성 테스트 <br />녹음 버튼을 누르고 <br/> 5초간 "아" 소리를 내주세요.</Text>
      <TestRecord />
      <Link href={"/"}><MoveButton value="초기 화면으로" width="auto" margin='10px' /></Link>
    </div>
  )
}