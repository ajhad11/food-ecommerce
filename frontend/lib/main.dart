import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:frontend/screens/spash_screen.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();

  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(
      statusBarColor: Colors.transparent,
      statusBarIconBrightness: Brightness.dark,
      systemNavigationBarColor: Color(0xFFFFFCF7),
      systemNavigationBarIconBrightness: Brightness.dark,
    ),
  );

  runApp(const FoodFlowApp());
}

class FoodFlowApp extends StatelessWidget {
  const FoodFlowApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'FoodFlow',
      theme: ThemeData(
        useMaterial3: true,
        scaffoldBackgroundColor: const Color(0xFFFFFCF7),
        fontFamily: 'Roboto',
      ),
      home: const FoodFlowSplashScreen(),
    );
  }
}
