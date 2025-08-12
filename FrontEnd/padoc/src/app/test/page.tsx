import Link from "next/link";
import TestGuideContainer from "@/components/organisms/testGuideContainer";
import MoveButton from "@/components/atoms/moveButton";

import styles from './testGuide.module.css';

export default function TestGuidePage() {
  return (
    <main className={styles.page}>
      <div className={styles.surface}>
        <header className={styles.headerBar}>
          <h1 className={styles.title}>파킨슨 테스트 안내</h1>
          <p className={styles.subtitle}>
            음성 기반 자가 점검을 시작하기 전에 준비 사항과 진행 방법을 확인하세요.
          </p>
        </header>

        {/* 안내 카드 */}
        <section className={styles.contentCard} aria-labelledby="guide-title">
          <h2 id="guide-title" className={styles.sectionTitle}>진행 방법</h2>
          <div className={styles.cardBody}>
            {/* 가운데 정렬 래퍼 */}
            <div className={styles.guideBody}>
              {/* 부드러운 배경의 안내 패널 */}
              <div className={styles.noticePanel}>
                {/* 내부 컴포넌트(문구/버튼)는 그대로 두고 스타일만 */}
                <TestGuideContainer />
              </div>

              {/* TestGuideContainer 안의 버튼이 있어도 중앙 정렬되지만,
                  혹시 외부에서 별도 버튼을 추가할 경우 대비해 공간 확보 */}
            </div>
          </div>
        </section>

        {/* 하단 액션: 홈으로 */}
        <div className={styles.actions}>
          <Link href="/">
            <MoveButton
              value="홈 화면으로 이동"
              width="20rem"
              height="5rem"
              fontSize="2rem"
              backgroundColor="#1976D2"
              color="#FFFFFF"
              borderRadius="0.75rem"
              margin="0"
            />
          </Link>
        </div>
      </div>
    </main>
  );
}