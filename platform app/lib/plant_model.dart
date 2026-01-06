class Plant {
  final String? name;
  final String? imageUrl;
  final String? ndviUrl;
  final String? diseaseUrl;
  final String? description;
  final String? ssg;
  final int? plantId;
  final bool? alert;

  Plant({
    this.name,
    this.imageUrl,
    this.ndviUrl,
    this.diseaseUrl,
    this.description,
    this.ssg,
    this.plantId,
    this.alert
  });

  
  factory Plant.fromJson(Map<String, dynamic> json) {
    return Plant(
      name: json['name'] as String?,
      imageUrl: json['image'] as String?,
      ndviUrl: json['image_ndvi'] as String?,
      diseaseUrl: json['image_disease'] as String?,
      description: json['description'] as String?,
      ssg: json['ssg'] as String?,
      plantId: json['plantId'] as int?,
      alert: json['alert'] as bool?,

    );
  }

  
  Map<String, dynamic> toJson() {
    return {
      'name': name,
      'imageUrl': imageUrl,
      'ndviUrl': ndviUrl,
      'diseaseUrl': diseaseUrl,
      'description': description,
      'ssg': ssg,
      'plantId': plantId,
    };
  }
}
