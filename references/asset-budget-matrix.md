# Asset Budget Matrix

## Triangles per asset class
| Class | Mobile | PC/Console |
| --- | --- | --- |
| Hero character | 15-30k | 40-80k |
| NPC | 3-8k | 10-20k |
| Weapon/prop | 500-3k | 3-8k |
| Environment module | 200-1.5k | 2-5k |
| Background silhouette | 100-500 | 500-2k |

## Materials
| Class | Max material slots |
| --- | --- |
| Prop | 1-2 |
| Character | 2-4 |
| Module | 1 (shared atlas) |

## Textures
| Use | Mobile | Desktop |
| --- | --- | --- |
| Prop albedo | 512-1024 | 1024-2048 |
| Character atlas | 1024-2048 | 2048-4096 |
| Normal map | half albedo res | same as albedo |
| Masks | 512, packed channels | 1024 |

Format: ASTC/ETC2 on mobile, BC7 on desktop. Power-of-two. Mipmaps on.

## Bones
| Class | Mobile | Desktop |
| --- | --- | --- |
| Character | <= 60 | <= 120 |
| Prop (rigid) | 1-3 | 1-5 |
| Influences per vertex | <= 4 | <= 4 |

## LODs
| LOD | Triangles | Distance |
| --- | --- | --- |
| 0 | 100% | 0-10 m |
| 1 | 50% | 10-25 m |
| 2 | 25% | 25-50 m |
| 3 | 10% or billboard | 50 m+ |

## Roblox specifics
- `MeshPart` over unions for skinned/complex shapes.
- `RenderFidelity`: Automatic for most, Precise only for hero.
- `CollisionFidelity`: Box/Hull unless accurate collision is gameplay-relevant.
- Texture memory counts against the client; audit with the developer console.
