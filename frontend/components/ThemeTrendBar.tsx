import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { palette } from "../app/theme";

type Props = {
  theme: string;
  count: number;
  maxCount: number;
};

export function ThemeTrendBar({ theme, count, maxCount }: Props) {
  const widthPercent = maxCount <= 0 ? 0 : Math.max((count / maxCount) * 100, 8);
  return (
    <View style={styles.wrapper}>
      <View style={styles.row}>
        <Text style={styles.theme}>{theme.replace("_", " ")}</Text>
        <Text style={styles.count}>{count}</Text>
      </View>
      <View style={styles.track}>
        <View style={[styles.fill, { width: `${widthPercent}%` }]} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: {
    marginBottom: 14,
  },
  row: {
    flexDirection: "row",
    justifyContent: "space-between",
    marginBottom: 6,
  },
  theme: {
    color: palette.textPrimary,
    textTransform: "capitalize",
    fontSize: 14,
  },
  count: {
    color: palette.textMuted,
    fontSize: 13,
  },
  track: {
    backgroundColor: palette.accentSoft,
    borderRadius: 8,
    height: 10,
    overflow: "hidden",
  },
  fill: {
    backgroundColor: palette.accent,
    height: "100%",
    borderRadius: 8,
  },
});

