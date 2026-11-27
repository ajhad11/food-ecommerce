import 'package:flutter_test/flutter_test.dart';

import 'package:frontend/main.dart';
import 'package:frontend/screens/login_screen.dart';
import 'package:frontend/screens/spash_screen.dart';

void main() {
  testWidgets('Splash screen navigates to login screen', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const FoodFlowApp());
    expect(find.byType(FoodFlowSplashScreen), findsOneWidget);

    await tester.pump(const Duration(seconds: 3));
    await tester.pumpAndSettle();

    expect(find.byType(LoginScreen), findsOneWidget);
  });
}
