import React, { useState } from "react";
import { Alert, Pressable, StyleSheet, Text, View } from "react-native";
import { NativeStackScreenProps } from "@react-navigation/native-stack";
import { useAuth } from "../context/AuthContext";
import { palette } from "../theme";
import { AppTextInput } from "../../components/AppTextInput";
import { PrimaryButton } from "../../components/PrimaryButton";

type AuthStackParamList = {
  Login: undefined;
  Register: undefined;
};

type Props = NativeStackScreenProps<AuthStackParamList, "Login">;

export function LoginScreen({ navigation }: Props) {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async () => {
    setSubmitting(true);
    try {
      await login(email.trim(), password);
    } catch (error: any) {
      Alert.alert("Login failed", error?.response?.data?.detail ?? "Please verify your credentials.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Drishti</Text>
      <Text style={styles.subtitle}>Observe. Reflect. Awaken.</Text>

      <AppTextInput
        autoCapitalize="none"
        keyboardType="email-address"
        placeholder="Email"
        value={email}
        onChangeText={setEmail}
      />
      <AppTextInput
        placeholder="Password"
        secureTextEntry
        value={password}
        onChangeText={setPassword}
      />
      <PrimaryButton label="Login" onPress={submit} loading={submitting} />

      <Pressable onPress={() => navigation.navigate("Register")}>
        <Text style={styles.link}>Create account</Text>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: palette.bg,
    padding: 20,
    justifyContent: "center",
  },
  title: {
    fontSize: 32,
    fontWeight: "700",
    color: palette.textPrimary,
  },
  subtitle: {
    color: palette.textMuted,
    marginBottom: 24,
  },
  link: {
    color: palette.accent,
    textAlign: "center",
    marginTop: 18,
    fontWeight: "600",
  },
});

