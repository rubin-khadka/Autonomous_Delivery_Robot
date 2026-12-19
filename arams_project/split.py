import glob, os

# Current directory
current_dir = '/content/gdrive/My Drive/yolo/data/images'

print("Current Directory:", current_dir)

# Percentage of images to be used for the test set
percentage_test = 5

# Create and/or truncate train.txt and test.txt
file_train = open('/content/gdrive/My Drive/yolo/data/train.txt', 'w')
file_test = open('/content/gdrive/My Drive/yolo/data/test.txt', 'w')

# Populate train.txt and test.txt
counter = 1
index_test = round(100 / percentage_test)
for pathAndFilename in glob.iglob(os.path.join(current_dir, "*.jpg")):
    print("Found image:", pathAndFilename)
    title, ext = os.path.splitext(os.path.basename(pathAndFilename))

    if counter == index_test:
        counter = 1
        file_test.write(os.path.join('/content/gdrive/My Drive/yolo/data/images', title + '.jpg') + "\n")
    else:
        file_train.write(os.path.join('/content/gdrive/My Drive/yolo/data/images', title + '.jpg') + "\n")
        counter = counter + 1
for pathAndFilename in glob.iglob(os.path.join(current_dir, "*.png")):
    print("Found image:", pathAndFilename)
    title, ext = os.path.splitext(os.path.basename(pathAndFilename))

    if counter == index_test:
        counter = 1
        file_test.write(os.path.join('/content/gdrive/My Drive/yolo/data/images', title + '.png') + "\n")
    else:
        file_train.write(os.path.join('/content/gdrive/My Drive/yolo/data/images', title + '.png') + "\n")
        counter = counter + 1
        
# Close the files
file_train.close()
file_test.close()

