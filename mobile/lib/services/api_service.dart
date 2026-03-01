import 'package:dio/dio.dart';
import '../models/scan_result.dart';

class ApiService {
  final Dio _dio;
  static const String baseUrl = 'http://localhost:8000/api/v1';
  String? _authToken;

  ApiService()
    : _dio = Dio(
        BaseOptions(
          baseUrl: baseUrl,
          connectTimeout: const Duration(seconds: 30),
          receiveTimeout: const Duration(seconds: 30),
          headers: {'Content-Type': 'application/json'},
        ),
      );

  void setAuthToken(String token) {
    _authToken = token;
    _dio.options.headers['Authorization'] = 'Bearer $token';
  }

  void clearAuthToken() {
    _authToken = null;
    _dio.options.headers.remove('Authorization');
  }

  bool get isAuthenticated => _authToken != null;

  // ── Auth ──────────────────────────────────────────────────

  Future<Map<String, dynamic>> register({
    required String email,
    required String password,
    String? fullName,
    String? institution,
    bool isFirstYear = false,
  }) async {
    try {
      final response = await _dio.post(
        '/auth/register',
        data: {
          'email': email,
          'password': password,
          'full_name': fullName,
          'institution': institution,
          'is_first_year': isFirstYear,
        },
      );
      return response.data;
    } on DioException catch (e) {
      throw Exception(_extractError(e));
    }
  }

  Future<String> login({
    required String email,
    required String password,
  }) async {
    try {
      final response = await _dio.post(
        '/auth/login',
        data: {'email': email, 'password': password},
      );
      final token = response.data['access_token'];
      setAuthToken(token);
      return token;
    } on DioException catch (e) {
      throw Exception(_extractError(e));
    }
  }

  // ── Phishing ──────────────────────────────────────────────

  Future<ScanResult> scanMessage(String messageText) async {
    try {
      final response = await _dio.post(
        '/phishing/scan',
        data: {'message_text': messageText},
      );

      if (response.statusCode == 200) {
        return ScanResult.fromJson(response.data);
      } else {
        throw Exception('Failed to scan message');
      }
    } on DioException catch (e) {
      throw Exception(_extractError(e));
    }
  }

  Future<List<ScanResult>> getScanHistory() async {
    try {
      final response = await _dio.get('/phishing/history');

      if (response.statusCode == 200) {
        final List<dynamic> data = response.data;
        return data.map((json) => ScanResult.fromJson(json)).toList();
      } else {
        throw Exception('Failed to load scan history');
      }
    } on DioException catch (e) {
      throw Exception(_extractError(e));
    }
  }

  // ── Privacy ───────────────────────────────────────────────

  Future<Map<String, dynamic>> analyzeForm({
    required String htmlContent,
    String? formPurpose,
  }) async {
    try {
      final response = await _dio.post(
        '/privacy/analyze-form',
        data: {'html_content': htmlContent, 'form_purpose': formPurpose},
      );
      return response.data;
    } on DioException catch (e) {
      throw Exception(_extractError(e));
    }
  }

  // ── Dashboard ─────────────────────────────────────────────

  Future<Map<String, dynamic>> getDashboardStats() async {
    try {
      final response = await _dio.get('/dashboard/stats');
      return response.data;
    } on DioException catch (e) {
      throw Exception(_extractError(e));
    }
  }

  Future<Map<String, dynamic>> getDailyTip() async {
    try {
      final response = await _dio.get('/dashboard/daily-tip');
      return response.data;
    } on DioException catch (e) {
      throw Exception(_extractError(e));
    }
  }

  // ── Helpers ───────────────────────────────────────────────

  String _extractError(DioException e) {
    if (e.response != null && e.response!.data is Map) {
      return e.response!.data['detail'] ?? 'An error occurred';
    }
    return e.message ?? 'Network error';
  }
}
