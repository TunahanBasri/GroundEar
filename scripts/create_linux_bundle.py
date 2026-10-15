"""Geriye uyumlu Linux paketleme giriş noktası.

Yeni paketleyici arşivi ``dist/archives/GroundEar-Linux.zip`` altına yazar
ve hiçbir model ağırlığını veya yerel logu dahil etmez.
"""

from package_dist import package_linux


if __name__ == "__main__":
    package_linux()
