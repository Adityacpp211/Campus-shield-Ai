import 'package:flutter/foundation.dart';
import '../models/scan_result.dart';
import '../services/api_service.dart';

class ScanProvider with ChangeNotifier {
  final ApiService _apiService = ApiService();

  ScanResult? _currentScan;
  List<ScanResult> _scanHistory = [];
  bool _isLoading = false;

  ScanResult? get currentScan => _currentScan;
  List<ScanResult> get scanHistory => _scanHistory;
  bool get isLoading => _isLoading;

  Future<void> scanMessage(String messageText) async {
    _isLoading = true;
    notifyListeners();

    try {
      final result = await _apiService.scanMessage(messageText);
      _currentScan = result;
      _scanHistory.insert(0, result);
      notifyListeners();
    } catch (e) {
      _isLoading = false;
      notifyListeners();
      rethrow;
    }

    _isLoading = false;
    notifyListeners();
  }

  Future<void> loadScanHistory() async {
    _isLoading = true;
    notifyListeners();

    try {
      _scanHistory = await _apiService.getScanHistory();
      notifyListeners();
    } catch (e) {
      _isLoading = false;
      notifyListeners();
      rethrow;
    }

    _isLoading = false;
    notifyListeners();
  }

  void clearCurrentScan() {
    _currentScan = null;
    notifyListeners();
  }
}
