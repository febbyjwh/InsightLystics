import type { Explanation, ForecastIntegration, Input, Prediction, Recommendation } from './workflow';

type JsonRecord = Record<string, unknown>;

function record(value: unknown, name: string): JsonRecord {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) {
    throw new Error(`Respons API tidak valid: ${name} harus berupa objek.`);
  }
  return value as JsonRecord;
}

function string(value: unknown, name: string): string {
  if (typeof value !== 'string') throw new Error(`Respons API tidak valid: ${name} harus berupa teks.`);
  return value;
}

function number(value: unknown, name: string): number {
  if (typeof value !== 'number' || !Number.isFinite(value)) {
    throw new Error(`Respons API tidak valid: ${name} harus berupa angka.`);
  }
  return value;
}

function array(value: unknown, name: string): unknown[] {
  if (!Array.isArray(value)) throw new Error(`Respons API tidak valid: ${name} harus berupa daftar.`);
  return value;
}

async function post(path: string, body: JsonRecord): Promise<unknown> {
  const response = await fetch(`/api/forecast/${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const payload: unknown = await response.json();
  if (!response.ok) {
    const detail = record(payload, 'error').detail;
    throw new Error(typeof detail === 'string' ? detail : `Permintaan API gagal (${response.status}).`);
  }
  return payload;
}

function mapContribution(value: unknown, name: string) {
  const item = record(value, name);
  return {
    feature: string(item.label, `${name}.label`),
    inputValue: item.value === undefined ? '' : number(item.value, `${name}.value`),
    contribution: number(item.contribution, `${name}.contribution`),
    interpretation: string(item.interpretation, `${name}.interpretation`),
  };
}

export const forecastIntegration: ForecastIntegration = {
  async predict(input: Input): Promise<Prediction> {
    const payload = record(await post('predict', {
      kategori: input.category,
      avg_price: input.price,
      total_sold: input.units,
      active_products: input.products,
      avg_rating: input.rating,
      promo_active: input.promotion ? 'Ya' : 'Tidak',
    }), 'forecast');

    const trend = string(payload.trend, 'trend');
    return {
      id: string(payload.prediction_id, 'prediction_id'),
      category: string(payload.kategori, 'kategori'),
      growth: number(payload.prediction_result, 'prediction_result'),
      trend,
      trendLabel: trend === 'fluktuatif' ? 'relatif stabil' : trend,
      risk: string(payload.risk, 'risk'),
    };
  },

  async analyze(id: string): Promise<Explanation> {
    const payload = record(await post('analyze', { prediction_id: id }), 'analysis');
    const global = array(payload.global_importance, 'global_importance').map((item, index) => {
      const feature = record(item, `global_importance[${index}]`);
      return {
        feature: string(feature.label, `global_importance[${index}].label`),
        contribution: number(feature.contribution, `global_importance[${index}].contribution`),
      };
    });
    const local = array(payload.shap_local, 'shap_local').map((item, index) =>
      mapContribution(item, `shap_local[${index}]`),
    );
    const positive = array(payload.positive_factors, 'positive_factors').map((item, index) =>
      mapContribution(item, `positive_factors[${index}]`),
    );
    const negative = array(payload.negative_factors, 'negative_factors').map((item, index) =>
      mapContribution(item, `negative_factors[${index}]`),
    );
    const lime = array(payload.lime_local, 'lime_local').map((item, index) => {
      const row = record(item, `lime_local[${index}]`);
      return {
        feature: string(row.label, `lime_local[${index}].label`),
        contribution: number(row.contribution, `lime_local[${index}].contribution`),
        interpretation: string(row.interpretation, `lime_local[${index}].interpretation`),
      };
    });

    return {
      importance: global,
      localContributions: local,
      positiveFactors: positive,
      negativeFactors: negative,
      lime,
      conclusion: string(payload.conclusion, 'conclusion'),
      summary: {
        positiveFeatures: positive.length,
        negativeFeatures: negative.length,
        dominantFeature: global[0]?.feature,
        rawOutput: number(payload.raw_prediction_result, 'raw_prediction_result'),
        adjustedOutput: number(payload.prediction_result, 'prediction_result'),
      },
    };
  },

  async recommend(id: string): Promise<Recommendation> {
    const payload = record(await post('recommend', { prediction_id: id }), 'recommendation');
    const strategies = array(payload.strategies, 'strategies').map((value, index) => {
      const strategy = record(value, `strategies[${index}]`);
      return {
        title: string(strategy.title, `strategies[${index}].title`),
        priority: number(strategy.priority, `strategies[${index}].priority`),
        priorityLabel: string(strategy.priority_label, `strategies[${index}].priority_label`),
        impact: string(strategy.impact, `strategies[${index}].impact`),
        reasons: array(strategy.reasons, `strategies[${index}].reasons`).map((reason, reasonIndex) =>
          string(reason, `strategies[${index}].reasons[${reasonIndex}]`),
        ),
        steps: array(strategy.steps, `strategies[${index}].steps`).map((step, stepIndex) =>
          string(step, `strategies[${index}].steps[${stepIndex}]`),
        ),
        example: string(strategy.example, `strategies[${index}].example`),
      };
    });

    return {
      diagnosis: array(payload.diagnosis, 'diagnosis').map((item, index) =>
        string(item, `diagnosis[${index}]`),
      ),
      impacts: array(payload.marketing_impacts, 'marketing_impacts').map((item, index) =>
        string(item, `marketing_impacts[${index}]`),
      ),
      strategies,
    };
  },

  async pdf(id: string): Promise<Blob> {
    const response = await fetch('/api/forecast/pdf', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ prediction_id: id }),
    });
    if (!response.ok) {
      const payload: unknown = await response.json();
      const detail = record(payload, 'error').detail;
      throw new Error(typeof detail === 'string' ? detail : `Permintaan PDF gagal (${response.status}).`);
    }
    return response.blob();
  },
};
