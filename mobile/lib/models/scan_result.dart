class ScanResult {
  final int scanId;
  final bool isPhishing;
  final int riskScore;
  final double confidence;
  final String severity;
  final String summary;
  final String detailedExplanation;
  final String recommendation;
  final List<String> indicators;
  final String timestamp;

  ScanResult({
    required this.scanId,
    required this.isPhishing,
    required this.riskScore,
    required this.confidence,
    required this.severity,
    required this.summary,
    required this.detailedExplanation,
    required this.recommendation,
    required this.indicators,
    required this.timestamp,
  });

  factory ScanResult.fromJson(Map<String, dynamic> json) {
    return ScanResult(
      scanId: json['scan_id'] ?? 0,
      isPhishing: json['is_phishing'] ?? false,
      riskScore: json['risk_score'] ?? 0,
      confidence: (json['confidence'] ?? 0.0).toDouble(),
      severity: json['severity'] ?? 'LOW',
      summary: json['summary'] ?? '',
      detailedExplanation: json['detailed_explanation'] ?? '',
      recommendation: json['recommendation'] ?? '',
      indicators: List<String>.from(json['indicators'] ?? []),
      timestamp: json['timestamp'] ?? '',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'scan_id': scanId,
      'is_phishing': isPhishing,
      'risk_score': riskScore,
      'confidence': confidence,
      'severity': severity,
      'summary': summary,
      'detailed_explanation': detailedExplanation,
      'recommendation': recommendation,
      'indicators': indicators,
      'timestamp': timestamp,
    };
  }
}
