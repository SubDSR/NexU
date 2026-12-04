export interface Amenity {
  id: string
  name: string
  icon: string
}

export interface AmenityCategory {
  title: string
  amenities: Amenity[]
}
