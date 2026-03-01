import React, { useEffect, useState } from "react";
import { Alert, Pressable, ScrollView, StyleSheet, Switch, Text, View } from "react-native";
import { useAuth } from "../context/AuthContext";
import { palette } from "../theme";
import { AppTextInput } from "../../components/AppTextInput";
import { PrimaryButton } from "../../components/PrimaryButton";
import { getSettings, updateSettings } from "../../services/api";

const frequencies: Array<"biweekly" | "monthly" | "quarterly"> = ["biweekly", "monthly", "quarterly"];
const modes = ["guided", "silent"];

export function SettingsScreen() {
  const { user, logout } = useAuth();
  const [modePreference, setModePreference] = useState("guided");
  const [frequency, setFrequency] = useState<"biweekly" | "monthly" | "quarterly">("monthly");
  const [silentMode, setSilentMode] = useState(false);
  const [expoPushToken, setExpoPushToken] = useState("");
  const [timezone, setTimezone] = useState("UTC");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    const load = async () => {
      try {
        const data = await getSettings();
        setModePreference(data.mode_preference);
        setFrequency(data.frequency);
        setSilentMode(Boolean(data.silent_mode));
        setExpoPushToken(data.expo_push_token ?? "");
        setTimezone(data.timezone ?? "UTC");
      } catch {
        setModePreference(user?.mode_preference ?? "guided");
        setFrequency((user?.frequency as "biweekly" | "monthly" | "quarterly") ?? "monthly");
        setSilentMode(Boolean(user?.silent_mode));
      }
    };
    load();
  }, [user]);

  const save = async () => {
    setSaving(true);
    try {
      await updateSettings({
        mode_preference: modePreference,
        frequency,
        silent_mode: silentMode,
        expo_push_token: expoPushToken || null,
        timezone,
      });
      Alert.alert("Saved", "Preferences updated.");
    } catch (error: any) {
      Alert.alert("Save failed", error?.response?.data?.detail ?? "Please try again.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.title}>Settings</Text>
      <Text style={styles.subtitle}>Manage reminder cadence and reflection mode.</Text>

      <View style={styles.card}>
        <Text style={styles.label}>Reflection Mode</Text>
        <View style={styles.rowWrap}>
          {modes.map((mode) => (
            <Pressable
              key={mode}
              style={[styles.chip, modePreference === mode && styles.chipActive]}
              onPress={() => setModePreference(mode)}
            >
              <Text style={[styles.chipText, modePreference === mode && styles.chipTextActive]}>{mode}</Text>
            </Pressable>
          ))}
        </View>
      </View>

      <View style={styles.card}>
        <Text style={styles.label}>Reminder Frequency</Text>
        <View style={styles.rowWrap}>
          {frequencies.map((item) => (
            <Pressable
              key={item}
              style={[styles.chip, frequency === item && styles.chipActive]}
              onPress={() => setFrequency(item)}
            >
              <Text style={[styles.chipText, frequency === item && styles.chipTextActive]}>{item}</Text>
            </Pressable>
          ))}
        </View>
      </View>

      <View style={styles.card}>
        <View style={styles.switchRow}>
          <Text style={styles.label}>Silent Mode</Text>
          <Switch value={silentMode} onValueChange={setSilentMode} />
        </View>
        <Text style={styles.helper}>When enabled, reminders are skipped.</Text>
      </View>

      <View style={styles.card}>
        <Text style={styles.label}>Expo Push Token</Text>
        <AppTextInput
          placeholder="ExponentPushToken[...]"
          value={expoPushToken}
          onChangeText={setExpoPushToken}
        />
        <Text style={styles.label}>Timezone</Text>
        <AppTextInput placeholder="UTC" value={timezone} onChangeText={setTimezone} />
      </View>

      <PrimaryButton label="Save Settings" onPress={save} loading={saving} />
      <View style={{ height: 12 }} />
      <PrimaryButton label="Logout" onPress={logout} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: palette.bg,
  },
  content: {
    padding: 16,
    paddingBottom: 24,
  },
  title: {
    fontSize: 24,
    fontWeight: "700",
    color: palette.textPrimary,
  },
  subtitle: {
    color: palette.textMuted,
    marginBottom: 14,
  },
  card: {
    backgroundColor: palette.card,
    borderWidth: 1,
    borderColor: palette.border,
    borderRadius: 12,
    padding: 12,
    marginBottom: 12,
  },
  label: {
    color: palette.textPrimary,
    fontWeight: "600",
    marginBottom: 8,
  },
  helper: {
    color: palette.textMuted,
    fontSize: 12,
  },
  rowWrap: {
    flexDirection: "row",
    gap: 8,
    flexWrap: "wrap",
  },
  chip: {
    borderWidth: 1,
    borderColor: palette.border,
    borderRadius: 100,
    paddingVertical: 6,
    paddingHorizontal: 12,
  },
  chipActive: {
    borderColor: palette.accent,
    backgroundColor: palette.accentSoft,
  },
  chipText: {
    color: palette.textMuted,
    textTransform: "capitalize",
  },
  chipTextActive: {
    color: palette.accent,
    fontWeight: "700",
  },
  switchRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 8,
  },
});

