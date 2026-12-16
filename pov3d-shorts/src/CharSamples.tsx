// lineup of character looks for the user to pick: A classic, B gloves+sneakers, C full outfit (t-shirt, shorts)
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { M, boxG } from "../inkbeat/core/kit";
import { useFonts } from "../inkbeat/core/frame";
import { View } from "../inkbeat/core/View";
import { BallGuy } from "./BallGuy";
import type { GuyProps } from "./BallGuy";
import { POP } from "./PovAmapiano";

const pose = (wave: boolean): GuyProps => ({
  hip: [0, 0.8, 0], neck: [0, 1.22, 0.02], feet: [[-0.13, 0.04, 0.04], [0.13, 0.04, 0.04]],
  headRot: [0.05, 0.15, 0.08], handL: [-0.3, 0.95, 0.12], handR: wave ? [0.32, 1.6, 0.08] : [0.3, 0.95, 0.12],
  poleR: [1, 0.2, -0.1], eyes: "happy", mouth: "laugh", open: 0.55, blush: true,
});
const LOOKS: { x: number; p: Partial<GuyProps>; label: string }[] = [
  { x: -1.4, p: { look: "classic" }, label: "A  classic" },
  { x: 0, p: { look: "gloves", shoe: "#e8182f" }, label: "B  gloves + sneakers" },
  { x: 1.4, p: { look: "outfit", shirt: "#ff6a1f", shoe: "#1f5bff" }, label: "C  full outfit" },
];
export const CharSamples: React.FC = () => {
  const fonts = useFonts();
  const f = useCurrentFrame();
  const l = LOOKS[f % 3];
  if (!fonts) return <AbsoluteFill style={{ background: "#7ab8f0" }} />;
  return (
    <AbsoluteFill style={{ background: "#7ab8f0" }}>
      <View mood={POP} cam={{ pos: [0.25, 1.15, 3.3], look: [0, 0.98, 0], fov: 40 }} t={0} focus={[0, 1, 0]} blur={0.2}>
        <M g={boxG(40, 0.1, 40)} c="#cfc8be" tex="stone" p={[0, -0.05, 0]} cast={false} />
        <M g={boxG(40, 6, 0.2)} c="#9fd2ff" p={[0, 3, -3]} cast={false} />
        <BallGuy {...pose(true)} {...l.p} />
      </View>
    </AbsoluteFill>
  );
};
