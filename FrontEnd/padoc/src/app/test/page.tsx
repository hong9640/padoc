import Link from "next/link";
import TestGuideContainer from "@/components/organisms/testGuideContainer";
import MoveButton from "@/components/atoms/moveButton";

export default function TestGuidePage() {
  return (
    <main style={{ textAlign:"center" }}>
      <TestGuideContainer />
      <Link href={'/'}><MoveButton value="홈 화면으로 이동" /></Link>
    </main>
  );
}
