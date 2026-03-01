import React, { useEffect, useMemo, useState } from "react";
import { Alert, ScrollView, StyleSheet, Text, View } from "react-native";
import { useNavigation } from "@react-navigation/native";
import { fetchQuestions, submitCheckIn } from "../../services/api";
import { Question } from "../types";
import { palette } from "../theme";
import { AppTextInput } from "../../components/AppTextInput";
import { PrimaryButton } from "../../components/PrimaryButton";

type AnswerMap = Record<number, string>;

const fallbackPrompts = [
  "Where did you avoid honest self-contact this week?",
  "What emotion was hardest to sit with?",
  "Where did fear shape your behavior?",
  "When did you seek noise instead of silence?",
  "What one act would align you with your values now?",
];

export function CheckInScreen() {
  const navigation = useNavigation();
  const [questions, setQuestions] = useState<Question[]>([]);
  const [answers, setAnswers] = useState<AnswerMap>({});
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const loadQuestions = async () => {
      try {
        const data = await fetchQuestions();
        if (data.length > 0) {
          setQuestions(data.slice(0, 5));
          return;
        }
      } catch {
        // Fallback prompts keep the flow usable if the API seed has not run yet.
      }
      setQuestions(
        fallbackPrompts.map((text, index) => ({
          id: index + 1,
          text,
          category: "general",
          is_active: true,
        }))
      );
    };
    loadQuestions();
  }, []);

  const isValid = useMemo(
    () => questions.every((q) => (answers[q.id] ?? "").trim().length >= 3),
    [answers, questions]
  );

  const submit = async () => {
    if (!isValid) {
      Alert.alert("Complete all prompts", "Please write at least a short response for each prompt.");
      return;
    }
    setLoading(true);
    try {
      await submitCheckIn({
        responses: questions.map((q) => ({ question_id: q.id, answer: answers[q.id].trim() })),
      });
      Alert.alert("Check-in complete", "Themes and recommendations are ready.");
      navigation.navigate("Recommendations" as never);
    } catch (error: any) {
      Alert.alert("Submission failed", error?.response?.data?.detail ?? "Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.title}>Reflective Check-In</Text>
      <Text style={styles.subtitle}>Five prompts. One honest pause.</Text>

      {questions.map((question, index) => (
        <View key={question.id} style={styles.card}>
          <Text style={styles.prompt}>{index + 1}. {question.text}</Text>
          <AppTextInput
            multiline
            numberOfLines={4}
            textAlignVertical="top"
            value={answers[question.id] ?? ""}
            onChangeText={(value) => setAnswers((prev) => ({ ...prev, [question.id]: value }))}
            placeholder="Write what is true right now..."
          />
        </View>
      ))}

      <PrimaryButton label="Submit Check-In" onPress={submit} loading={loading} />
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
    paddingBottom: 28,
  },
  title: {
    fontSize: 24,
    fontWeight: "700",
    color: palette.textPrimary,
  },
  subtitle: {
    color: palette.textMuted,
    marginBottom: 12,
  },
  card: {
    backgroundColor: palette.card,
    borderColor: palette.border,
    borderWidth: 1,
    borderRadius: 12,
    padding: 12,
    marginBottom: 12,
  },
  prompt: {
    color: palette.textPrimary,
    marginBottom: 10,
    lineHeight: 20,
    fontWeight: "500",
  },
});

