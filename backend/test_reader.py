from tools.file_reader import read_file_content

content = read_file_content(
    r"C:\Users\X489593\OneDrive - Old Mutual\project\oml-mfs-mdm-mastering-dmp-service\src\app\core\security\permissions.ts"
)

print(content[:1000])