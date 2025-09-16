import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.offsetbox import OffsetImage, AnnotationBbox


def paint(final_array):
    fig, ax = plt.subplots(2, 4, figsize=(8, 4))

    # Vẽ từng cell trong grid với nhãn tương ứng
    for i in range(2):
        for j in range(4):
            label = final_array[i][j]
            if label == 0:
                # Đọc hình car.svg và vẽ nó vào trung tâm của ô grid
                car_img = mpimg.imread("car.jpg")
                ax[i, j].imshow(car_img, extent=(0.5, 1.5, 0.5, 1.5))
            else:
                ax[i, j].imshow([[label]], cmap='binary', interpolation='nearest', extent=(0.5, 1.5, 0.5, 1.5))
                ax[i, j].text(1, 1, str(label), ha='center', va='center', color='black')
            
            ax[i, j].set(xticks=[], yticks=[])

    # Lưu ảnh thành file
    plt.savefig("grid_image_with_car.png", bbox_inches='tight', pad_inches=0)
