import 'package:flutter/material.dart';
import 'package:frontend/screens/login_screen.dart';

class FoodFlowSplashScreen extends StatefulWidget {
  const FoodFlowSplashScreen({super.key});

  @override
  State<FoodFlowSplashScreen> createState() => _FoodFlowSplashScreenState();
}

class _FoodFlowSplashScreenState extends State<FoodFlowSplashScreen> {
  @override
  void initState() {
    super.initState();
    _navigateToHome();
  }

  Future<void> _navigateToHome() async {
    await Future.delayed(const Duration(seconds: 3));

    if (!mounted) return;

    Navigator.pushReplacement(
      context,
      MaterialPageRoute(builder: (context) => const LoginScreen()),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Image.asset('assets/images/Logo.png', width: 400, height: 400),

          const CircularProgressIndicator(color: Colors.orange, strokeWidth: 3),
        ],
      ),
    );
  }
}
