
import 'package:florabot/welcome_page.dart';
import 'package:flutter/material.dart';
import 'package:firebase_core/firebase_core.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
await Firebase.initializeApp(
    options:  FirebaseOptions(
    apiKey: 'AIzaSyD3j_7R1tWyH-nD3FYg0el6gopMusgQPpQ',
    appId: '1:464411630438:android:57fb61b3dcd3d31b9ac6a7',
    messagingSenderId: '464411630438',
    projectId: 'florabot-e043a',
  )
);
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      home: WelcomePage(),
    );
  }
} 