import React from "react";
import { StyleSheet, TextInput, TextInputProps } from "react-native";
import { palette } from "../app/theme";

export function AppTextInput(props: TextInputProps) {
  return <TextInput placeholderTextColor={palette.textMuted} style={styles.input} {...props} />;
}

const styles = StyleSheet.create({
  input: {
    borderWidth: 1,
    borderColor: palette.border,
    borderRadius: 10,
    paddingHorizontal: 14,
    paddingVertical: 10,
    color: palette.textPrimary,
    backgroundColor: palette.card,
    marginBottom: 12,
  },
});

