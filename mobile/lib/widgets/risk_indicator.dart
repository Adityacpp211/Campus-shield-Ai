import 'package:flutter/material.dart';

class RiskIndicator extends StatelessWidget {
  final int riskScore;
  final String severity;
  final bool isPhishing;

  const RiskIndicator({
    super.key,
    required this.riskScore,
    required this.severity,
    required this.isPhishing,
  });

  @override
  Widget build(BuildContext context) {
    Color severityColor = _getSeverityColor();
    IconData severityIcon = _getSeverityIcon();

    return Card(
      elevation: 4,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: Container(
        padding: const EdgeInsets.all(20),
        decoration: BoxDecoration(
          gradient: LinearGradient(
            colors: [severityColor.withValues(alpha: 0.08), Colors.white],
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
          ),
          borderRadius: BorderRadius.circular(16),
        ),
        child: Column(
          children: [
            // Risk Score Circle
            Container(
              width: 120,
              height: 120,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: severityColor.withValues(alpha: 0.08),
                border: Border.all(color: severityColor, width: 8),
              ),
              child: Center(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Text(
                      '$riskScore',
                      style: TextStyle(
                        fontSize: 40,
                        fontWeight: FontWeight.bold,
                        color: severityColor,
                      ),
                    ),
                    Text(
                      'Risk Score',
                      style: TextStyle(fontSize: 12, color: severityColor),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),

            // Severity Badge
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              decoration: BoxDecoration(
                color: severityColor,
                borderRadius: BorderRadius.circular(20),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(severityIcon, color: Colors.white, size: 20),
                  const SizedBox(width: 8),
                  Text(
                    severity.toUpperCase(),
                    style: const TextStyle(
                      color: Colors.white,
                      fontWeight: FontWeight.bold,
                      fontSize: 16,
                    ),
                  ),
                ],
              ),
            ),

            if (isPhishing) ...[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.red.shade50,
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.red.shade200),
                ),
                child: Row(
                  children: [
                    Icon(Icons.warning, color: Colors.red.shade700),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        'Phishing Attempt Detected',
                        style: TextStyle(
                          color: Colors.red.shade900,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Color _getSeverityColor() {
    switch (severity.toUpperCase()) {
      case 'CRITICAL':
        return Colors.red.shade700;
      case 'HIGH':
        return Colors.orange.shade700;
      case 'MEDIUM':
        return Colors.amber.shade700;
      case 'LOW':
        return Colors.green.shade700;
      default:
        return Colors.grey;
    }
  }

  IconData _getSeverityIcon() {
    switch (severity.toUpperCase()) {
      case 'CRITICAL':
        return Icons.dangerous;
      case 'HIGH':
        return Icons.warning;
      case 'MEDIUM':
        return Icons.error_outline;
      case 'LOW':
        return Icons.check_circle;
      default:
        return Icons.info;
    }
  }
}
