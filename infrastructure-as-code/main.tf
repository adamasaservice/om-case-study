variable "files" {
  default = 5
}

locals {
  file_map = {
    for i in range(var.files) :
    "file${i}" => i
  }
}

resource "local_file" "foo" {
  for_each = local.file_map

  content  = "# Some content for file ${each.value}"
  filename = "${each.key}.txt"
}
