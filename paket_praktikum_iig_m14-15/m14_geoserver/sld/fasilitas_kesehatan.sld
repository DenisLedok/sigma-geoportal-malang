<?xml version="1.0" encoding="UTF-8"?>
<StyledLayerDescriptor version="1.0.0"
  xmlns="http://www.opengis.net/sld" xmlns:ogc="http://www.opengis.net/ogc"
  xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.opengis.net/sld http://schemas.opengis.net/sld/1.0.0/StyledLayerDescriptor.xsd">
  <NamedLayer>
    <Name>fasilitas_kesehatan</Name>
    <UserStyle>
      <Title>Fasilitas kesehatan per jenis</Title>
      <FeatureTypeStyle>
        <Rule>
          <Name>Rumah Sakit</Name><Title>Rumah Sakit</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>jenis</ogc:PropertyName><ogc:Literal>Rumah Sakit</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PointSymbolizer><Graphic>
            <Mark><WellKnownName>cross</WellKnownName>
              <Fill><CssParameter name="fill">#A50F15</CssParameter></Fill>
              <Stroke><CssParameter name="stroke">#FFFFFF</CssParameter><CssParameter name="stroke-width">1</CssParameter></Stroke>
            </Mark><Size>14</Size>
          </Graphic></PointSymbolizer>
        </Rule>
        <Rule>
          <Name>Puskesmas</Name><Title>Puskesmas</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>jenis</ogc:PropertyName><ogc:Literal>Puskesmas</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PointSymbolizer><Graphic>
            <Mark><WellKnownName>cross</WellKnownName>
              <Fill><CssParameter name="fill">#DE2D26</CssParameter></Fill>
              <Stroke><CssParameter name="stroke">#FFFFFF</CssParameter><CssParameter name="stroke-width">1</CssParameter></Stroke>
            </Mark><Size>11</Size>
          </Graphic></PointSymbolizer>
        </Rule>
        <Rule>
          <Name>Puskesmas Pembantu</Name><Title>Puskesmas Pembantu</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>jenis</ogc:PropertyName><ogc:Literal>Puskesmas Pembantu</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PointSymbolizer><Graphic>
            <Mark><WellKnownName>square</WellKnownName>
              <Fill><CssParameter name="fill">#FB6A4A</CssParameter></Fill>
              <Stroke><CssParameter name="stroke">#FFFFFF</CssParameter><CssParameter name="stroke-width">1</CssParameter></Stroke>
            </Mark><Size>9</Size>
          </Graphic></PointSymbolizer>
        </Rule>
        <Rule>
          <Name>Klinik</Name><Title>Klinik</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>jenis</ogc:PropertyName><ogc:Literal>Klinik</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PointSymbolizer><Graphic>
            <Mark><WellKnownName>circle</WellKnownName>
              <Fill><CssParameter name="fill">#FC9272</CssParameter></Fill>
              <Stroke><CssParameter name="stroke">#FFFFFF</CssParameter><CssParameter name="stroke-width">1</CssParameter></Stroke>
            </Mark><Size>8</Size>
          </Graphic></PointSymbolizer>
        </Rule>
      </FeatureTypeStyle>
    </UserStyle>
  </NamedLayer>
</StyledLayerDescriptor>
