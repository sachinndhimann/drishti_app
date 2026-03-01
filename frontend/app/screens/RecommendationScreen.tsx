import React, { useCallback, useState } from "react";
import { RefreshControl, ScrollView, StyleSheet, Text, View } from "react-native";
import { useFocusEffect } from "@react-navigation/native";
import { fetchRecommendations } from "../../services/api";
import { Recommendation } from "../types";
import { palette } from "../theme";

export function RecommendationScreen() {
  const [items, setItems] = useState<Recommendation[]>([]);
  const [refreshing, setRefreshing] = useState(false);

  const load = async () => {
    setRefreshing(true);
    try {
      const recommendations = await fetchRecommendations();
      setItems(recommendations);
    } finally {
      setRefreshing(false);
    }
  };

  useFocusEffect(
    useCallback(() => {
      load();
    }, [])
  );

  return (
    <ScrollView
      style={styles.container}
      contentContainerStyle={styles.content}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={load} />}
    >
      <Text style={styles.title}>Wisdom Recommendations</Text>
      <Text style={styles.subtitle}>Grounded practices based on your latest themes.</Text>

      {items.length === 0 ? (
        <View style={styles.emptyCard}>
          <Text style={styles.emptyText}>Complete a check-in to see personalized recommendations.</Text>
        </View>
      ) : (
        items.map((item) => (
          <View key={item.id} style={styles.card}>
            <View style={styles.metaRow}>
              <Text style={styles.theme}>{item.theme.replace("_", " ")}</Text>
              <Text style={styles.type}>{item.type.replace("_", " ")}</Text>
            </View>
            <Text style={styles.contentText}>{item.content}</Text>
          </View>
        ))
      )}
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
    borderColor: palette.border,
    borderWidth: 1,
    borderRadius: 12,
    padding: 12,
    marginBottom: 10,
  },
  metaRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    marginBottom: 8,
  },
  theme: {
    fontSize: 12,
    color: palette.accent,
    textTransform: "capitalize",
    fontWeight: "700",
  },
  type: {
    fontSize: 12,
    color: palette.warning,
    textTransform: "capitalize",
  },
  contentText: {
    color: palette.textPrimary,
    lineHeight: 20,
  },
  emptyCard: {
    backgroundColor: palette.card,
    borderColor: palette.border,
    borderWidth: 1,
    borderRadius: 12,
    padding: 16,
  },
  emptyText: {
    color: palette.textMuted,
  },
});

