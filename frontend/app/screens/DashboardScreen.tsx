import React, { useCallback, useMemo, useState } from "react";
import { RefreshControl, ScrollView, StyleSheet, Text, View } from "react-native";
import { useFocusEffect } from "@react-navigation/native";
import { fetchRecentCheckins, fetchThemeTrends } from "../../services/api";
import { RecentCheckIn, ThemeTrendPoint } from "../types";
import { palette } from "../theme";
import { ThemeTrendBar } from "../../components/ThemeTrendBar";

export function DashboardScreen() {
  const [trend, setTrend] = useState<ThemeTrendPoint[]>([]);
  const [recent, setRecent] = useState<RecentCheckIn[]>([]);
  const [refreshing, setRefreshing] = useState(false);

  const maxCount = useMemo(() => trend.reduce((acc, curr) => Math.max(acc, curr.count), 0), [trend]);

  const load = async () => {
    setRefreshing(true);
    try {
      const [trendItems, recentItems] = await Promise.all([fetchThemeTrends(), fetchRecentCheckins()]);
      setTrend(trendItems);
      setRecent(recentItems);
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
      <Text style={styles.title}>Reflection Dashboard</Text>
      <Text style={styles.subtitle}>Theme frequency and recent check-ins.</Text>

      <View style={styles.card}>
        <Text style={styles.sectionTitle}>Theme Trend</Text>
        {trend.length === 0 ? (
          <Text style={styles.emptyText}>No trend data yet.</Text>
        ) : (
          trend.map((item) => (
            <ThemeTrendBar key={item.theme} theme={item.theme} count={item.count} maxCount={maxCount} />
          ))
        )}
      </View>

      <View style={styles.card}>
        <Text style={styles.sectionTitle}>Recent Check-Ins</Text>
        {recent.length === 0 ? (
          <Text style={styles.emptyText}>No recent check-ins found.</Text>
        ) : (
          recent.map((item) => (
            <View key={item.id} style={styles.recentItem}>
              <Text style={styles.recentDate}>{new Date(item.timestamp).toLocaleString()}</Text>
              <Text style={styles.recentThemes}>
                {item.detected_themes.length ? item.detected_themes.join(", ") : "No themes detected"}
              </Text>
            </View>
          ))
        )}
      </View>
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
    borderColor: palette.border,
    borderWidth: 1,
    borderRadius: 12,
    padding: 12,
    marginBottom: 12,
  },
  sectionTitle: {
    fontWeight: "700",
    marginBottom: 10,
    color: palette.textPrimary,
  },
  emptyText: {
    color: palette.textMuted,
  },
  recentItem: {
    paddingVertical: 8,
    borderBottomWidth: 1,
    borderBottomColor: palette.border,
  },
  recentDate: {
    color: palette.textPrimary,
    fontSize: 13,
    marginBottom: 4,
  },
  recentThemes: {
    color: palette.textMuted,
    fontSize: 13,
    textTransform: "capitalize",
  },
});

